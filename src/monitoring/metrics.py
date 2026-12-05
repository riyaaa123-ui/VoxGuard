from sqlalchemy import func
from sqlalchemy.orm import Session
from src.storage.models import CallRecord, ViolationRecord

def get_system_metrics(db: Session):
    total_calls = db.query(func.count(CallRecord.id)).scalar() or 0
    flagged_calls = db.query(func.count(CallRecord.id)).filter(CallRecord.status == 'FLAGGED').scalar() or 0
    passed_calls = total_calls - flagged_calls
    total_violations = db.query(func.count(ViolationRecord.id)).scalar() or 0
    by_cat = db.query(ViolationRecord.category, func.count(ViolationRecord.id)).group_by(ViolationRecord.category).all()
    by_sev = db.query(ViolationRecord.severity, func.count(ViolationRecord.id)).group_by(ViolationRecord.severity).all()
    flag_rate = round((flagged_calls / total_calls) * 100, 2) if total_calls else 0.0
    return {
        'total_calls': total_calls,
        'flagged_calls': flagged_calls,
        'passed_calls': passed_calls,
        'flag_rate_percent': flag_rate,
        'total_violations': total_violations,
        'violations_by_category': {k: v for k, v in by_cat},
        'violations_by_severity': {k: v for k, v in by_sev},
    }
