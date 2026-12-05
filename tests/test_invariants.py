import pytest
from src.api.schemas import CallRequest, ConversationTurn
from src.verification.invariants import InvariantViolationError, verify_analysis_invariants
def test_persistence_and_idempotent_duplicate(client):
    payload = {
        "call_id": "CALL_TEST_1",
        "agent_id": "AGENT_01",
        "transcript": [
            {"speaker": "customer", "text": "Should I invest?"},
            {"speaker": "agent", "text": "You must invest right now."},
        ],
    }
    r1 = client.post("/calls/analyze", json=payload)
    assert r1.status_code == 200
    assert r1.json()["duplicate"] is False
    assert r1.json()["status"] == "FLAGGED"

    r2 = client.post("/calls/analyze", json=payload)
    assert r2.status_code == 200
    assert r2.json()["duplicate"] is True

    r3 = client.get("/calls/CALL_TEST_1")
    assert r3.status_code == 200
    assert r3.json()["total_violations"] == 1

def test_conflicting_duplicate_returns_409(client):
    base = {
        "call_id": "CALL_CONFLICT_1",
        "agent_id": "AGENT_01",
        "transcript": [{"speaker": "agent", "text": "Standard disclaimer."}],
    }
    assert client.post("/calls/analyze", json=base).status_code == 200
    conflict = {
        "call_id": "CALL_CONFLICT_1",
        "agent_id": "AGENT_01",
        "transcript": [{"speaker": "agent", "text": "Guaranteed profit!"}],
    }
    res = client.post("/calls/analyze", json=conflict)
    assert res.status_code == 409

def test_invariant_rejects_status_mismatch():
    call = CallRequest(
        call_id="CALL_INV_1",
        agent_id="AGENT_01",
        transcript=[ConversationTurn(speaker="agent", text="Hello")],
    )
    with pytest.raises(InvariantViolationError):
        verify_analysis_invariants(call, "FLAGGED", [])
