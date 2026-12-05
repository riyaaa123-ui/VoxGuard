import re
from src.api.schemas import ConversationTurn
from src.detection.policy_config import NEGATION_PATTERNS, POLICIES

COMPILED_NEGATIONS = [re.compile(p, re.IGNORECASE) for p in NEGATION_PATTERNS]
COMPILED_POLICIES = [
    {
        "category": p["category"],
        "severity": p["severity"],
        "description": p["description"],
        "patterns": [re.compile(pat, re.IGNORECASE) for pat in p["patterns"]],
    }
    for p in POLICIES
]

def _is_negated(sentence: str, match_start: int) -> bool:
    prefix = sentence[max(0, match_start - 40):match_start]
    return any(p.search(prefix) for p in COMPILED_NEGATIONS)

def analyze_transcript(transcript: list[ConversationTurn]) -> list[dict]:
    violations = []
    for turn in transcript:
        if turn.speaker != "agent":
            continue
        sentences = re.split(r"[.!?]+\s*", turn.text)
        for policy in COMPILED_POLICIES:
            flagged = False
            for sentence in sentences:
                if not sentence.strip():
                    continue
                for pattern in policy["patterns"]:
                    m = pattern.search(sentence)
                    if m and not _is_negated(sentence, m.start()):
                        violations.append({
                            "category": policy["category"],
                            "severity": policy["severity"],
                            "evidence": turn.text,
                            "description": policy["description"],
                        })
                        flagged = True
                        break
                if flagged:
                    break
    return violations
