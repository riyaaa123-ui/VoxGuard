import json, subprocess, sys
from fastapi.testclient import TestClient
from src.main import app
from scripts.benchmark import bench_engine, bench_e2e

print("=== 1. Running Automated Invariant & Rule Tests ===")
subprocess.run([sys.executable, "-m", "pytest", "-v"], check=True)

print("\n=== 2. Running End-to-End Sample Evaluation ===")
calls = json.load(open("data/sample_calls.json", encoding="utf-8"))
with TestClient(app) as client:
    for c in calls:
        r = client.post("/calls/analyze", json=c)
        print(c["call_id"], "->", r.status_code, r.json()["status"], "violations:", r.json()["total_violations"])
    print("Metrics:", client.get("/metrics").json())

print("\n=== 3. Running Performance Benchmarks ===")
bench_engine()
bench_e2e()
