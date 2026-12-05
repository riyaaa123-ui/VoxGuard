# VoxGuard

AI Voice Agent Safety & Invariant Verification (Yubi Engineering Campus Challenge - Problem 4).

## One-Command End-to-End Execution (Under 1 Minute)

### Local Python
```bash
pip install -r requirements.txt && python -m scripts.run_eval
```

### Docker
```bash
docker build -t voxguard . && docker run --rm voxguard python -m scripts.run_eval
```

### Start Live API Server
```bash
uvicorn src.main:app --host 0.0.0.0 --port 8000
```

## API Endpoints
- `GET /health` - Service health check
- `POST /calls/analyze` - Analyze transcript, enforce invariants, persist audit record
- `GET /calls/{call_id}` - Retrieve stored audit record
- `GET /metrics` - System-wide call and violation metrics
