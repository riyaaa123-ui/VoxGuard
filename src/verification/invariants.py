import hashlib
import json
from src.api.schemas import CallRequest

class InvariantViolationError(Exception):
    pass

def compute_payload_hash(call: CallRequest) -> str:
    canonical = {
        "call_id": call.call_id,
        "agent_id": call.agent_id,
        "transcript": [{"speaker": t.speaker, "text": t.text} for t in call.transcript],
    }
    serialized = json.dumps(canonical, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

def verify_analysis_invariants(call: CallRequest, status: str, violations: list[dict]) -> None:
    if not call.transcript:
        raise InvariantViolationError("Transcript cannot be empty.")
    count = len(violations)
    if status == "FLAGGED" and count == 0:
        raise InvariantViolationError("Status is FLAGGED but zero violations were recorded.")
    if status == "PASSED" and count > 0:
        raise InvariantViolationError(f"Status is PASSED despite {count} detected violations.")
    if status not in ("PASSED", "FLAGGED"):
        raise InvariantViolationError(f"Invalid analysis status: {status}")
    agent_turns = [t.text for t in call.transcript if t.speaker == "agent"]
    for v in violations:
        evidence = v.get("evidence", "")
        if not any(evidence in agent_text for agent_text in agent_turns):
            raise InvariantViolationError("Violation evidence does not match any agent turn.")
