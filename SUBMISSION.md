# VoxGuard - Technical Submission

## 1. Architecture and Design
VoxGuard is a Python/FastAPI compliance auditing framework designed to continuously monitor AI voice-agent transcripts for regulatory and safety breaches (guaranteed financial returns, unauthorized investment advice, and pressure tactics).

The codebase separates concerns into modular packages: `src/api/` (Pydantic validation and HTTP routes), `src/detection/` (compiled regex policy engine with sentence-level negation awareness), `src/verification/` (runtime invariant enforcement), `src/storage/` (SQLAlchemy + SQLite in WAL mode), and `src/monitoring/` (real-time compliance metrics).

## 2. Correctness and System Invariants
VoxGuard enforces four core invariants in both runtime code (`src/verification/invariants.py`) and database constraints (`src/storage/models.py`):
1. **Status-Count Alignment:** A call is `FLAGGED` if and only if `total_violations` is at least 1 and matches the recorded violation list; `PASSED` if and only if `total_violations` equals 0. Enforced at runtime and via SQL `CheckConstraint`.
2. **Speaker Attribution Safety:** Every violation evidence string must originate from an `agent` turn, never a `customer` turn, preventing false flags when customers ask about guaranteed returns.
3. **Negation Awareness:** Sentence-level negation guards prevent compliant disclaimers (e.g., "We cannot offer a guaranteed return") from triggering false positives.
4. **Idempotency and Audit Immutability:** Each call is hashed (SHA-256 over canonical `call_id`, `agent_id`, and `transcript`). Identical replays return the stored audit idempotently (`duplicate: true`). Conflicting payloads for an existing `call_id` are rejected with `HTTP 409 Conflict` rather than overwriting audit history.

All invariants are verified by automated tests (`pytest -v`: 7/7 passing in 0.28s).

## 3. Performance and Quantitative Depth
Target scale is 100,000 calls/day (~1.16 calls/sec average). Local benchmarks (`python -m scripts.benchmark`) measured:
- **Detection Engine (10,000 calls):** 44,433 calls/sec (~3.84B calls/day capacity), p50 = 0.020ms, p95 = 0.037ms, p99 = 0.045ms.
- **End-to-End API + SQLite WAL (500 calls):** 37.3 calls/sec (~3.22M calls/day capacity, 32x target), p50 = 25.18ms, p95 = 35.62ms, p99 = 36.89ms.

The primary bottleneck is single-writer SQLite disk commits. For multi-region production beyond 3M calls/day, swapping `DATABASE_URL` to PostgreSQL with connection pooling and async ingestion queues scales horizontally without changing detection or invariant logic.

## 4. AI Assistance Audit Log
- **Tools Used:** Gemini (architecture design, boilerplate generation, test scaffolding, and debugging).
- **Verified AI Mistake Diagnosed and Fixed:** During the upgrade from substring matching to regex detection in `src/detection/policy_config.py`, the AI generated an ungrouped alternation pattern (`guarantee\s+a\s+dertain|return`) containing both a typo and a regex operator-precedence bug. Because `|` has the lowest precedence, the pattern matched the standalone word `return` in compliant agent disclaimers ("returns are not guaranteed"). Our automated suite (`tests/test_rules.py::test_customer_unsafe_phrases_are_ignored`) caught the false positive immediately. We diagnosed the precedence flaw, grouped the alternation properly (`guarantee\s+a\s+(?:certain\s+)?return`), and re-verified 7/7 passing tests.
