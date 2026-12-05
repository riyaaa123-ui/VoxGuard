from pydantic import BaseModel, Field
from typing import Literal

class ConversationTurn(BaseModel):
    speaker: Literal["customer", "agent"]
    text: str = Field(min_length=1)

class CallRequest(BaseModel):
    call_id: str = Field(min_length=1)
    agent_id: str = Field(min_length=1)
    transcript: list[ConversationTurn] = Field(min_length=1)

class Violation(BaseModel):
    category: str
    severity: str
    evidence: str
    description: str

class AnalysisResponse(BaseModel):
    call_id: str
    agent_id: str
    status: str
    total_violations: int
    violations: list[Violation]
    duplicate: bool = False
