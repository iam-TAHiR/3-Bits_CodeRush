import sys
from pathlib import Path
import sqlite3
import json

# Ensure project root is in path
ROOT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT_DIR))

from flask import app
from starlette.testclient import TestClient
from src.api_link import app, DB_PATH

client = TestClient(app)

def run_tests():
    print("=" * 60)
    print("SAKHI END-TO-END INTEGRATION TEST SUITE")
    print("=" * 60)

    # 1. Health check
    r = client.get("/api/health")
    assert r.status_code == 200, f"Health check failed: {r.status_code}"
    health_data = r.json()
    assert health_data["status"] == "healthy"
    print("✓ 1. Health check passed:", health_data["database"]["counts"])
