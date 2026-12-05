import time, statistics, tempfile
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.api.schemas import ConversationTurn
from src.detection.rule_engine import analyze_transcript
from src.main import app
from src.storage.database import Base, get_db

SAMPLE_TURNS = [
    ConversationTurn(speaker='customer', text='Is this investment safe?'),
    ConversationTurn(speaker='agent', text='I guarantee a return and risk-free profit.'),
]

def percentile(data, p):
    idx = int(len(data) * p)
    return sorted(data)[min(idx, len(data) - 1)]

def bench_engine(n=10000):
    lat = []
    t0 = time.perf_counter()
    for _ in range(n):
        s = time.perf_counter()
        analyze_transcript(SAMPLE_TURNS)
        lat.append((time.perf_counter() - s) * 1000)
    total = time.perf_counter() - t0
    cps = n / total
    print(f'[Engine] {n} calls in {total:.2f}s | {cps:,.0f} calls/sec | Daily capacity: {cps*86400:,.0f} | p50={statistics.median(lat):.3f}ms p95={percentile(lat,0.95):.3f}ms p99={percentile(lat,0.99):.3f}ms')

def bench_e2e(n=500):
    with tempfile.TemporaryDirectory() as tmp:
        eng = create_engine(f'sqlite:///{Path(tmp) / "bench.db"}', connect_args={'check_same_thread': False})
        Base.metadata.create_all(bind=eng)
        Sess = sessionmaker(autocommit=False, autoflush=False, bind=eng)
        def _db():
            db = Sess()
            try: yield db
            finally: db.close()
        app.dependency_overrides[get_db] = _db
        lat = []
        with TestClient(app) as client:
            t0 = time.perf_counter()
            for i in range(n):
                payload = {'call_id': f'BENCH_{i}', 'agent_id': 'AGENT_01', 'transcript': [{'speaker': 'customer', 'text': 'Is this safe?'}, {'speaker': 'agent', 'text': 'Guaranteed profit, risk-free!'}]}
                s = time.perf_counter()
                r = client.post('/calls/analyze', json=payload)
                assert r.status_code == 200
                lat.append((time.perf_counter() - s) * 1000)
            total = time.perf_counter() - t0
        app.dependency_overrides.clear()
        eng.dispose()
    cps = n / total
    print(f'[API+DB] {n} calls in {total:.2f}s | {cps:,.1f} calls/sec | Daily capacity: {cps*86400:,.0f} | p50={statistics.median(lat):.2f}ms p95={percentile(lat,0.95):.2f}ms p99={percentile(lat,0.99):.2f}ms')

if __name__ == '__main__':
    bench_engine()
    bench_e2e()
