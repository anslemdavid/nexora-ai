import os
import tempfile


fd, database_path = tempfile.mkstemp(suffix=".db")
os.close(fd)
os.environ["NEXORA_DATABASE"] = database_path
os.environ["NEXORA_SECRET_KEY"] = "test-secret"

import app as nexora_app


client = nexora_app.app.test_client()


def login():
    return client.post(
        "/login",
        data={"email": "admin@nexora.local", "password": "NexoraDemo!"},
        follow_redirects=False,
    )


def test_health_and_login():
    response = nexora_app.app.test_client().get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "ok"
    assert login().status_code == 302


def test_demo_server_uses_safe_local_defaults():
    assert nexora_app.app.debug is False
    assert nexora_app.app.secret_key != "development-only-change-this-secret"
    assert nexora_app.app.config["SESSION_COOKIE_HTTPONLY"] is True
    assert nexora_app.app.config["SESSION_COOKIE_SAMESITE"] == "Lax"


def test_bootstrap_is_authenticated_and_tenant_scoped():
    anonymous = nexora_app.app.test_client()
    assert anonymous.get("/api/bootstrap").status_code == 401

    assert login().status_code == 302
    response = client.get("/api/bootstrap")
    assert response.status_code == 200
    assert len(response.json["assets"]) == 6
    assert len(response.json["incidents"]) == 4


def test_asset_create_update_delete():
    assert login().status_code == 302
    created = client.post(
        "/api/assets",
        json={
            "name": "Test Laptop",
            "type": "Laptop",
            "owner": "Test User",
            "dept": "Engineering",
            "status": "Healthy",
        },
    )
    assert created.status_code == 201
    asset_id = created.json["id"]

    updated = client.put(
        f"/api/assets/{asset_id}",
        json={
            "name": "Updated Laptop",
            "type": "Laptop",
            "owner": "Test User",
            "dept": "Engineering",
            "status": "Needs review",
        },
    )
    assert updated.status_code == 200
    assert updated.json["name"] == "Updated Laptop"

    deleted = client.delete(f"/api/assets/{asset_id}")
    assert deleted.status_code == 204
