import os
import tempfile
from dataclasses import replace

# Configure before importing the application settings.
_tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp.close()
os.environ["NEXORA_API_KEY"] = "test-secret-key"
os.environ["NEXORA_DATABASE_PATH"] = _tmp.name

from fastapi.testclient import TestClient
from app import main
from app import database
from app.main import app

client_context = TestClient(app)
client = client_context.__enter__()
HEADERS = {"Authorization": "Bearer test-secret-key", "X-Tenant-ID": "acme"}


def test_health_is_public():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_readiness_reports_operational_checks():
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "checks": {"authentication": "configured", "database": "ready"},
    }


def test_readiness_fails_when_authentication_is_unconfigured(monkeypatch):
    monkeypatch.setattr(main, "settings", replace(main.settings, api_key=""))
    response = client.get("/ready")
    assert response.status_code == 503
    assert response.json()["status"] == "not_ready"
    assert response.json()["checks"]["authentication"] == "not_configured"


def test_readiness_fails_when_database_is_unavailable(monkeypatch, tmp_path):
    monkeypatch.setattr(
        database,
        "settings",
        replace(database.settings, database_path=str(tmp_path)),
    )
    response = client.get("/ready")
    assert response.status_code == 503
    assert response.json()["status"] == "not_ready"
    assert response.json()["checks"]["database"] == "unavailable"


def test_asset_crud_and_tenant_isolation():
    created = client.post("/api/v1/assets", headers=HEADERS, json={
        "name": "Office Laptop", "category": "Laptop", "serial_number": "NX-100"
    })
    assert created.status_code == 201
    asset_id = created.json()["id"]
    assert len(client.get("/api/v1/assets", headers=HEADERS).json()) >= 1
    other_tenant = {**HEADERS, "X-Tenant-ID": "other-company"}
    assert all(x["id"] != asset_id for x in client.get("/api/v1/assets", headers=other_tenant).json())
    assert client.delete(f"/api/v1/assets/{asset_id}", headers=HEADERS).status_code == 204


def test_authentication_required():
    response = client.get("/api/v1/assets", headers={"X-Tenant-ID": "acme"})
    assert response.status_code == 401


def test_incident_create_and_validation():
    response = client.post("/api/v1/incidents", headers=HEADERS, json={
        "title": "VPN unavailable", "priority": "high", "description": "Remote access failing"
    })
    assert response.status_code == 201
    assert response.json()["priority"] == "high"
    invalid = client.post("/api/v1/incidents", headers=HEADERS, json={"title": "x", "priority": "urgent"})
    assert invalid.status_code == 422
