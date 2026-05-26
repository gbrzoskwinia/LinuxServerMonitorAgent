from datetime import datetime, timezone
import os

from fastapi.testclient import TestClient
from sqlalchemy import BigInteger

os.environ["DATABASE_URL"] = "sqlite+pysqlite:///:memory:"

from backend.app import models
from backend.app.main import app


client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_metric_payload_validation_rejects_invalid_cpu():
    payload = {
        "hostname": "linux-test",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "uptime_seconds": 100,
        "cpu_percent": 150,
        "ram_total_mb": 1024,
        "ram_used_mb": 512,
        "ram_percent": 50,
        "disk_total_gb": 50,
        "disk_used_gb": 10,
        "disk_percent": 20,
        "net_bytes_sent": 1,
        "net_bytes_recv": 1,
        "process_count": 100,
    }

    response = client.post("/api/metrics", json=payload)
    assert response.status_code == 422


def test_network_counters_use_big_integer_columns():
    assert isinstance(models.Metric.__table__.c.net_bytes_sent.type, BigInteger)
    assert isinstance(models.Metric.__table__.c.net_bytes_recv.type, BigInteger)
from datetime import datetime, timezone

from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_metric_payload_validation_rejects_invalid_cpu():
    payload = {
        "hostname": "linux-test",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "uptime_seconds": 100,
        "cpu_percent": 150,
        "ram_total_mb": 1024,
        "ram_used_mb": 512,
        "ram_percent": 50,
        "disk_total_gb": 50,
        "disk_used_gb": 10,
        "disk_percent": 20,
        "net_bytes_sent": 1,
        "net_bytes_recv": 1,
        "process_count": 100
    }

    response = client.post("/api/metrics", json=payload)
    assert response.status_code == 422