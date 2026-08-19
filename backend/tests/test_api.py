"""健康检查与基础测试。"""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_analyze_stock() -> None:
    resp = client.get("/api/v1/stocks/600519.SH/analysis")
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == "600519.SH"
    assert 0 <= body["total_score"] <= 100
    assert len(body["dimensions"]) == 5


def test_generate_report() -> None:
    resp = client.post("/api/v1/stocks/600519.SH/report", json={"code": "600519.SH"})
    assert resp.status_code == 200
    assert "sections" in resp.json()
