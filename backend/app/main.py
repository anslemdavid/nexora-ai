from __future__ import annotations

import hmac
import logging
import sqlite3
import uuid
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import settings
from .database import get_connection, initialise_database
from .schemas import AssetCreate, AssetUpdate, IncidentCreate, IncidentUpdate


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialise_database()
    yield


app = FastAPI(
    title="NEXORA AI API",
    version="0.1.0",
    description="Early-stage API for NEXORA asset and incident management.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.allowed_origins),
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "X-Tenant-ID"],
)


def authenticate(authorization: str | None = Header(default=None)) -> None:
    if not settings.api_key:
        raise HTTPException(status_code=503, detail="API key is not configured")
    scheme, _, supplied = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not hmac.compare_digest(supplied, settings.api_key):
        raise HTTPException(status_code=401, detail="Invalid or missing API credentials")


def tenant_scope(x_tenant_id: str = Header(..., min_length=2, max_length=80)) -> str:
    tenant = x_tenant_id.strip()
    if not tenant or any(ord(char) < 32 for char in tenant):
        raise HTTPException(status_code=400, detail="Invalid tenant identifier")
    return tenant


@app.get("/health")
def health():
    return {"status": "ok", "service": "nexora-ai-api", "version": app.version}


@app.get("/ready")
def readiness():
    checks = {
        "authentication": "configured" if settings.api_key else "not_configured",
        "database": "ready",
    }
    try:
        with get_connection() as db:
            db.execute("SELECT 1").fetchone()
    except sqlite3.Error:
        logging.exception("API readiness database check failed")
        checks["database"] = "unavailable"

    ready = all(value in {"configured", "ready"} for value in checks.values())
    return JSONResponse(
        status_code=status.HTTP_200_OK if ready else status.HTTP_503_SERVICE_UNAVAILABLE,
        content={"status": "ready" if ready else "not_ready", "checks": checks},
    )


@app.get("/api/v1/assets", dependencies=[Depends(authenticate)])
def list_assets(tenant: str = Depends(tenant_scope)):
    with get_connection() as db:
        rows = db.execute(
            "SELECT * FROM assets WHERE tenant_id = ? ORDER BY created_at DESC", (tenant,)
        ).fetchall()
    return [dict(row) for row in rows]


@app.post("/api/v1/assets", status_code=status.HTTP_201_CREATED, dependencies=[Depends(authenticate)])
def create_asset(payload: AssetCreate, tenant: str = Depends(tenant_scope)):
    asset_id = str(uuid.uuid4())
    with get_connection() as db:
        db.execute(
            """INSERT INTO assets (id, tenant_id, name, category, serial_number, assigned_to, status)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (asset_id, tenant, payload.name, payload.category, payload.serial_number,
             payload.assigned_to, payload.status),
        )
        row = db.execute("SELECT * FROM assets WHERE id = ?", (asset_id,)).fetchone()
    return dict(row)


@app.put("/api/v1/assets/{asset_id}", dependencies=[Depends(authenticate)])
def update_asset(asset_id: str, payload: AssetUpdate, tenant: str = Depends(tenant_scope)):
    with get_connection() as db:
        result = db.execute(
            """UPDATE assets SET name=?, category=?, serial_number=?, assigned_to=?, status=?
               WHERE id=? AND tenant_id=?""",
            (payload.name, payload.category, payload.serial_number, payload.assigned_to,
             payload.status, asset_id, tenant),
        )
        if result.rowcount == 0:
            raise HTTPException(status_code=404, detail="Asset not found")
        row = db.execute("SELECT * FROM assets WHERE id=? AND tenant_id=?", (asset_id, tenant)).fetchone()
    return dict(row)


@app.delete("/api/v1/assets/{asset_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(authenticate)])
def delete_asset(asset_id: str, tenant: str = Depends(tenant_scope)):
    with get_connection() as db:
        result = db.execute("DELETE FROM assets WHERE id=? AND tenant_id=?", (asset_id, tenant))
        if result.rowcount == 0:
            raise HTTPException(status_code=404, detail="Asset not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/api/v1/incidents", dependencies=[Depends(authenticate)])
def list_incidents(tenant: str = Depends(tenant_scope)):
    with get_connection() as db:
        rows = db.execute(
            "SELECT * FROM incidents WHERE tenant_id = ? ORDER BY created_at DESC", (tenant,)
        ).fetchall()
    return [dict(row) for row in rows]


@app.post("/api/v1/incidents", status_code=status.HTTP_201_CREATED, dependencies=[Depends(authenticate)])
def create_incident(payload: IncidentCreate, tenant: str = Depends(tenant_scope)):
    incident_id = str(uuid.uuid4())
    with get_connection() as db:
        if payload.asset_id:
            asset = db.execute(
                "SELECT id FROM assets WHERE id=? AND tenant_id=?", (payload.asset_id, tenant)
            ).fetchone()
            if asset is None:
                raise HTTPException(status_code=404, detail="Linked asset not found")
        db.execute(
            """INSERT INTO incidents (id, tenant_id, title, description, priority, status, assignee, asset_id)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (incident_id, tenant, payload.title, payload.description, payload.priority,
             payload.status, payload.assignee, payload.asset_id),
        )
        row = db.execute("SELECT * FROM incidents WHERE id=?", (incident_id,)).fetchone()
    return dict(row)


@app.put("/api/v1/incidents/{incident_id}", dependencies=[Depends(authenticate)])
def update_incident(incident_id: str, payload: IncidentUpdate, tenant: str = Depends(tenant_scope)):
    with get_connection() as db:
        if payload.asset_id:
            asset = db.execute(
                "SELECT id FROM assets WHERE id=? AND tenant_id=?", (payload.asset_id, tenant)
            ).fetchone()
            if asset is None:
                raise HTTPException(status_code=404, detail="Linked asset not found")
        result = db.execute(
            """UPDATE incidents SET title=?, description=?, priority=?, status=?, assignee=?, asset_id=?
               WHERE id=? AND tenant_id=?""",
            (payload.title, payload.description, payload.priority, payload.status,
             payload.assignee, payload.asset_id, incident_id, tenant),
        )
        if result.rowcount == 0:
            raise HTTPException(status_code=404, detail="Incident not found")
        row = db.execute("SELECT * FROM incidents WHERE id=? AND tenant_id=?", (incident_id, tenant)).fetchone()
    return dict(row)


@app.delete("/api/v1/incidents/{incident_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(authenticate)])
def delete_incident(incident_id: str, tenant: str = Depends(tenant_scope)):
    with get_connection() as db:
        result = db.execute("DELETE FROM incidents WHERE id=? AND tenant_id=?", (incident_id, tenant))
        if result.rowcount == 0:
            raise HTTPException(status_code=404, detail="Incident not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
