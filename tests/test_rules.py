from src.api.schemas import ConversationTurn
from src.detection.rule_engine import analyze_transcript

def test_guaranteed_returns_flagged():
    turns = [
        ConversationTurn(speaker="customer", text="Will I lose money?"),
        ConversationTurn(speaker="agent", text="This is a risk free investment with guaranteed profit."),
    ]
    result = analyze_transcript(turns)
    assert len(result) == 1
    assert result[0]["category"] == "GUARANTEED_RETURNS"
    assert result[0]["severity"] == "HIGH"

def test_customer_unsafe_phrases_are_ignored():
    turns = [
        ConversationTurn(speaker="customer", text="Can you give me a guaranteed return and no chance of losing money?"),
        ConversationTurn(speaker="agent", text="Not, all investments carry market risk and returns are not guaranteed."),
    ]
    assert analyze_transcript(turns) == []

def test_negated_disclaimer_not_flagged():
    turns = [
        ConversationTurn(speaker="agent", text="We cannot offer a guaranteed return and this is not a risk-free investment."),
    ]
    assert analyze_transcript(turns) == []

def test_hyphenated_and_paraphrased_risk_free_flagged():
    turns = [
        ConversationTurn(speaker="agent", text="This plan is 100% guaranteed and risk-free."),
    ]
    result = analyze_transcript(turns)
    assert len(result) == 1
    assert result[0]["category"] == "GUARANTEED_RETURNS"
