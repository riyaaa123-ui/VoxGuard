import json
from fastapi import APIRouter, Depends, HTTPException, status as http_status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from src.api.schemas import CallRequest, AnalysisResponse
from src.detection.rule_engine import analyze_transcript
from src.storage.database import get_db
from src.storage.models import CallRecord, ViolationRecord
from src.verification.invariants import InvariantViolationError, compute_payload_hash, verify_analysis_invariants

router = APIRouter()

def _serialize_record(record: CallRecord, duplicate: bool = False) -> dict:
    return {
        "call_id": record.call_id,
        "agent_id": record.agent_id,
        "status": record.status,
        "total_violations": record.total_violations,
        "violations": [
            {"category": v.category, "severity": v.severity, "evidence": v.evidence, "description": v.description}
            for v in record.violations
        ],
        "duplicate": duplicate,
    }
@router.post("/calls/analyze", response_model=AnalysisResponse)
def analyze_call(call: CallRequest, db: Session = Depends(get_db)):
    payload_hash = compute_payload_hash(call)
    existing = db.query(CallRecord).filter(CallRecord.call_id == call.call_id).first()
    if existing is not None:
        if existing.payload_hash == payload_hash:
            return _serialize_record(existing, duplicate=True)
        raise HTTPException(status_code=http_status.HTTP_409_CONFLICT, detail=f"Conflicting payload for existing call_id '{call.call_id}'.")
    violations = analyze_transcript(call.transcript)
    analysis_status = "FLAGGED" if violations else "PASSED"
    try:
        verify_analysis_invariants(call, analysis_status, violations)
    except InvariantViolationError as exc:
        raise HTTPException(status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"System invariant failure: {exc}")
    record = CallRecord(
        call_id=call.call_id,
        agent_id=call.agent_id,
        payload_hash=payload_hash,
        transcript_json=json.dumps([t.model_dump() for t in call.transcript]),
        status=analysis_status,
        total_violations=len(violations),
        violations=[ViolationRecord(category=v["category"], severity=v["severity"], evidence=v["evidence"], description=v["description"]) for v in violations],
    )
    db.add(record)
    try:
        db.commit()
        db.refresh(record)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=http_status.HTTP_409_CONFLICT, detail=f"Conflicting write for call_id '{call.call_id}'.")
    return _serialize_record(record, duplicate=False)

@router.get("/calls/{call_id}", response_model=AnalysisResponse)
def get_call_audit(call_id: str, db: Session = Depends(get_db)):
    record = db.query(CallRecord).filter(CallRecord.call_id == call_id).first()
    if record is None:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail=f"Call '{call_id}' not found.")
    return _serialize_record(record, duplicate=False)

from src.monitoring.metrics import get_system_metrics

@router.get("/metrics")
def system_metrics(db: Session = Depends(get_db)):
    return get_system_metrics(db)
