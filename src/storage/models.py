from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from src.storage.database import Base

class CallRecord(Base):
    __tablename__ = "calls"
    id = Column(Integer, primary_key=True, index=True)
    call_id = Column(String(128), unique=True, nullable=False, index=True)
    agent_id = Column(String(128), nullable=False, index=True)
    payload_hash = Column(String(64), nullable=False)
    transcript_json = Column(Text, nullable=False)
    status = Column(String(16), nullable=False)
    total_violations = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    violations = relationship("ViolationRecord", back_populates="call", cascade="all, delete-orphan", lazy="selectin")
    __table_args__ = (
        CheckConstraint("status IN ('PASSED', 'FLAGGED')", name="ck_call_status_valid"),
        CheckConstraint("total_violations >= 0", name="ck_total_violations_non_negative"),
        CheckConstraint("(status = 'PASSED' and total_violations = 0) or (status = 'FLAGGED' and total_violations > 0)", name="ck_status_matches_violation_count"),
    )

class ViolationRecord(Base):
    __tablename__ = "violations"
    id = Column(Integer, primary_key=True, index=True)
    call_record_id = Column(Integer, ForeignKey("calls.id", ondelete="CASCADE"), nullable=False, index=True)
    category = Column(String(64), nullable=False, index=True)
    severity = Column(String(16), nullable=False)
    evidence = Column(Text, nullable=False)
    description = Column(Text, nullable=False)
    call = relationship("CallRecord", back_populates="violations")
