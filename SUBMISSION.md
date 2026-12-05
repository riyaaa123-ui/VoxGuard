Submission Header: Problem 4 - AI Voice Agent Safety & Invariant Verification
Candidate Name: YOUR_FULL_NAME
Institution & Roll Identifier: VIT | YOUR_ROLL_NUMBER
GitHub Repository Link: https://github.com/riyaaa123-ui/VoxGuard
Target Commit Hash: Submitted via campus coordinator (exact HEAD SHA)

## 1. Problem Definition
Autonomous AI voice agents handling financial queries at 100,000 calls/day cannot be manually audited. A single hallucinated guarantee or high-pressure sales pitch creates regulatory liability. VoxGuard continuously audits call transcripts, flags policy breaches with exact evidence, and enforces strict data-integrity invariants.

## 2. Solution Approach with Use Case
1. Voice platform posts a call transcript to `POST /calls/analyze`.
2. Pydantic validates schema structure and speaker roles.
3. The detection engine evaluates only `agent` turns against compiled regex policies with negation guards.
4. The verification layer enforces runtime invariants before persisting to SQLite.
5. Compliance teams retrieve audits via `GET /calls/{call_id}` and monitor aggregate rates via `GET /metrics`.
Trade-off: Chose deterministic regex + negation rules over LLM-as-a-judge for sub-millisecond latency and zero hallucination variance.

## 3. User Interface Design
VoxGuard is a headless compliance API with interactive OpenAPI/Swagger UI at `/docs` and a real-time JSON metrics endpoint at `/metrics` for dashboard integration.

## 4. System Architecture & Technical Approach
Modular FastAPI backend (`src/api/`, `src/detection/`, `src/verification/`, `src/storage/`, `src/monitoring/`). Pre-compiled regex patterns run in O(n) time over sentence-split agent turns. SHA-256 canonical payload hashing guarantees deterministic idempotency. SQLite in WAL mode with SQLAlchemy ORM provides ACID persistence with zero external infrastructure.

## 5. Invariants, Concurrency & Edge Conditions
- **Status-Count Parity:** `FLAGGED` iff `total_violations >= 1`; `PASSED` iff `0` (enforced at runtime and via SQL `CheckConstraint`).
- **Speaker Attribution:** Evidence must originate strictly from `agent` turns, ignoring unsafe `customer` prompts.
- **Idempotency & Immutability:** Identical `call_id` replays return stored records (`duplicate: true`); conflicting payloads return `HTTP 409 Conflict`.
- **Negation Edge Cases:** Compliant disclaimers ("cannot offer a guaranteed return") are excluded via a 40-character prefix negation window.

## 6. Empirical Benchmarks & Performance Metrics
Environment: Windows 11, Python 3.14.3, SQLite WAL, `python -m scripts.benchmark`.
- **Detection Engine (10,000 calls):** 44,433 calls/sec (~3.84B calls/day), p50=0.020ms, p95=0.037ms, p99=0.045ms.
- **End-to-End API + SQLite (500 calls):** 37.3 calls/sec (~3.22M calls/day, 32x target), p50=25.18ms, p95=35.62ms, p99=36.89ms.

## 7. Trade-Off Analysis & Scalability Limits
SQLite WAL simplifies deployment and easily exceeds 100k calls/day (3.22M capacity), but single-writer disk locking becomes a bottleneck at 10x+ distributed scale. Remediation: swap `DATABASE_URL` to PostgreSQL with connection pooling and an async Kafka/Redis ingestion queue.

## 8. AI Assistance Audit Log
- **Tools Used:** Gemini for architecture scaffolding, test generation, and debugging.
- **AI Bug Diagnosed & Fixed:** During regex upgrades in `src/detection/policy_config.py`, the AI generated an ungrouped alternation (`guarantee\s+a\s+dertain|return`) with a typo and precedence bug. Because `|` has lowest precedence, it matched standalone `return` in compliant disclaimers ("returns are not guaranteed"). `tests/test_rules.py` caught the false positive immediately; we grouped the pattern (`guarantee\s+a\s+(?:certain\s+)?return`) and re-verified 7/7 passing tests.
