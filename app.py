import os
import secrets
import sqlite3
from functools import wraps
from pathlib import Path

from flask import Flask, jsonify, redirect, render_template_string, request, session
from werkzeug.security import check_password_hash, generate_password_hash


BASE_DIR = Path(__file__).resolve().parent
DATABASE = Path(os.environ.get("NEXORA_DATABASE", BASE_DIR / "nexora.db"))
app = Flask(__name__, static_folder=str(BASE_DIR))
app.secret_key = os.environ.get("NEXORA_SECRET_KEY", "development-only-change-this-secret")
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")


def db():
    con = sqlite3.connect(DATABASE)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def init_db():
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    with db() as con:
        con.executescript(
            """
            CREATE TABLE IF NOT EXISTS companies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_id INTEGER NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'admin',
                FOREIGN KEY(company_id) REFERENCES companies(id)
            );
            CREATE TABLE IF NOT EXISTS assets (
                id TEXT PRIMARY KEY,
                company_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                type TEXT NOT NULL,
                owner TEXT NOT NULL,
                dept TEXT NOT NULL,
                status TEXT NOT NULL,
                seen TEXT NOT NULL,
                FOREIGN KEY(company_id) REFERENCES companies(id)
            );
            CREATE TABLE IF NOT EXISTS incidents (
                id TEXT PRIMARY KEY,
                company_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                requester TEXT NOT NULL,
                priority TEXT NOT NULL,
                status TEXT NOT NULL,
                assignee TEXT NOT NULL,
                updated TEXT NOT NULL,
                FOREIGN KEY(company_id) REFERENCES companies(id)
            );
            CREATE TABLE IF NOT EXISTS controls (
                company_id INTEGER PRIMARY KEY,
                data TEXT NOT NULL,
                FOREIGN KEY(company_id) REFERENCES companies(id)
            );
            """
        )
        company = con.execute("SELECT id FROM companies WHERE name = ?", ("Demo Company",)).fetchone()
        if company is None:
            cur = con.execute("INSERT INTO companies(name) VALUES (?)", ("Demo Company",))
            company_id = cur.lastrowid
        else:
            company_id = company["id"]
        if con.execute("SELECT id FROM users WHERE email = ?", ("admin@nexora.local",)).fetchone() is None:
            con.execute(
                "INSERT INTO users(company_id,email,password_hash,role) VALUES (?,?,?,?)",
                (company_id, "admin@nexora.local", generate_password_hash("NexoraDemo!"), "admin"),
            )
        seed_workspace(con, company_id)


def seed_workspace(con, company_id):
    if con.execute("SELECT 1 FROM assets WHERE company_id = ?", (company_id,)).fetchone():
        return
    assets = [
        ("NX-DEV-0241", "ThinkPad X1 Carbon", "Laptop", "Mia Schneider", "Operations", "Healthy", "5 min ago"),
        ("NX-DEV-0242", "MacBook Pro 14", "Laptop", "Noah Weber", "Engineering", "Healthy", "12 min ago"),
        ("NX-DEV-0243", "Dell OptiPlex 7010", "Desktop", "Sofia Patel", "Finance", "Needs review", "Yesterday"),
        ("NX-DEV-0244", "iPhone 15", "Mobile", "Ethan Brown", "Sales", "Healthy", "18 min ago"),
        ("NX-DEV-0245", "HP EliteBook 840", "Laptop", "Lena Fischer", "Human Resources", "Offline", "3 days ago"),
        ("NX-DEV-0246", "ThinkCentre M90q", "Desktop", "Oliver Klein", "Support", "Healthy", "32 min ago"),
    ]
    con.executemany(
        "INSERT INTO assets(id,company_id,name,type,owner,dept,status,seen) VALUES (?,?,?,?,?,?,?,?)",
        [(asset_id, company_id, *rest) for asset_id, *rest in assets],
    )
    incidents = [
        ("INC-1048", "VPN connection unavailable", "Mia Schneider", "High", "Open", "Network Team", "18 min ago"),
        ("INC-1047", "Wireless connectivity issue", "Noah Weber", "High", "Waiting", "Network Team", "2 hours ago"),
        ("INC-1046", "Software installation request", "Sofia Patel", "Low", "Resolved", "IT Support", "Yesterday"),
        ("INC-1045", "Shared printer unavailable", "Ethan Brown", "Medium", "In progress", "IT Support", "Yesterday"),
    ]
    con.executemany(
        "INSERT INTO incidents(id,company_id,title,requester,priority,status,assignee,updated) VALUES (?,?,?,?,?,?,?,?)",
        [(incident_id, company_id, *rest) for incident_id, *rest in incidents],
    )
    import json
    con.execute(
        "INSERT OR REPLACE INTO controls(company_id,data) VALUES (?,?)",
        (
            company_id,
            json.dumps([
                {"name": "Multi-factor authentication", "detail": "Identity protection", "done": True},
                {"name": "Endpoint protection", "detail": "Managed device baseline", "done": True},
                {"name": "Backup restore test", "detail": "Recovery evidence", "done": False},
                {"name": "Privileged access review", "detail": "Administrative accounts", "done": False},
                {"name": "Security awareness", "detail": "Staff training", "done": True},
                {"name": "Patch management review", "detail": "Operating system updates", "done": False},
            ]),
        ),
    )


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            if request.path.startswith("/api/"):
                return jsonify(error="Authentication required"), 401
            return redirect("/login")
        return view(*args, **kwargs)
    return wrapped


def company_id():
    return session["company_id"]


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with db() as con:
            user = con.execute(
                "SELECT id,company_id,password_hash FROM users WHERE email = ?", (email,)
            ).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["company_id"] = user["company_id"]
            session["email"] = email
            return redirect("/")
        error = "Invalid email or password."
    return render_template_string(
        """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
        <title>NEXORA AI - Sign in</title><style>body{font-family:system-ui;background:#080d16;color:#edf4fb;display:grid;place-items:center;min-height:100vh;margin:0}.card{width:min(380px,calc(100% - 40px));background:#101927;border:1px solid #25364b;border-radius:18px;padding:28px}.brand{color:#69d9e8;letter-spacing:3px;font-weight:bold}input,button{box-sizing:border-box;width:100%;padding:11px;margin-top:9px;border-radius:9px;border:1px solid #30475d;font:inherit}input{background:#0b131d;color:white}button{background:#69d9e8;color:#07131d;font-weight:bold;border:0}.error{color:#ff8290}.note{color:#91a2b7;font-size:12px}</style>
        <form class="card" method="post"><div class="brand">NEXORA AI</div><h1>Sign in</h1>{% if error %}<p class="error">{{error}}</p>{% endif %}<label>Email<input name="email" type="email" required value="admin@nexora.local"></label><label>Password<input name="password" type="password" required></label><button>Sign in</button><p class="note">Development account: admin@nexora.local / NexoraDemo!</p></form>""",
        error=error,
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/")
@login_required
def index():
    return app.send_static_file("index.html")


@app.route("/api/bootstrap")
@login_required
def bootstrap():
    cid = company_id()
    with db() as con:
        assets = [dict(row) for row in con.execute("SELECT * FROM assets WHERE company_id = ? ORDER BY id", (cid,))]
        incidents = [dict(row) for row in con.execute("SELECT * FROM incidents WHERE company_id = ? ORDER BY id DESC", (cid,))]
        controls_row = con.execute("SELECT data FROM controls WHERE company_id = ?", (cid,)).fetchone()
    import json
    controls = json.loads(controls_row["data"]) if controls_row else []
    return jsonify(assets=assets, incidents=incidents, controls=controls)


@app.route("/api/assets", methods=["POST"])
@login_required
def create_asset():
    data = request.get_json(silent=True) or {}
    asset_id = data.get("id") or "NX-DEV-" + secrets.token_hex(3).upper()
    values = (
        asset_id,
        company_id(),
        data.get("name", ""),
        data.get("type", "Other"),
        data.get("owner", ""),
        data.get("dept", ""),
        data.get("status", "Needs review"),
        data.get("seen", "Just now"),
    )
    with db() as con:
        con.execute(
            "INSERT INTO assets(id,company_id,name,type,owner,dept,status,seen) VALUES (?,?,?,?,?,?,?,?)",
            values,
        )
    return jsonify(id=asset_id, name=values[2], type=values[3], owner=values[4], dept=values[5], status=values[6], seen=values[7]), 201


@app.route("/api/assets/<asset_id>", methods=["PUT", "DELETE"])
@login_required
def asset(asset_id):
    cid = company_id()
    with db() as con:
        if con.execute("SELECT 1 FROM assets WHERE id = ? AND company_id = ?", (asset_id, cid)).fetchone() is None:
            return jsonify(error="Asset not found"), 404
        if request.method == "DELETE":
            con.execute("DELETE FROM assets WHERE id = ? AND company_id = ?", (asset_id, cid))
            return "", 204
        data = request.get_json(silent=True) or {}
        con.execute(
            "UPDATE assets SET name=?,type=?,owner=?,dept=?,status=?,seen=? WHERE id=? AND company_id=?",
            (data.get("name"), data.get("type"), data.get("owner"), data.get("dept"), data.get("status"), data.get("seen", "Just updated"), asset_id, cid),
        )
        row = con.execute("SELECT * FROM assets WHERE id=? AND company_id=?", (asset_id, cid)).fetchone()
    return jsonify(dict(row))


@app.route("/api/incidents", methods=["POST"])
@login_required
def create_incident():
    data = request.get_json(silent=True) or {}
    incident_id = data.get("id") or "INC-" + secrets.token_hex(3).upper()
    values = (
        incident_id,
        company_id(),
        data.get("title", ""),
        data.get("requester", ""),
        data.get("priority", "Medium"),
        data.get("status", "Open"),
        data.get("assignee", ""),
        data.get("updated", "Just now"),
    )
    with db() as con:
        con.execute(
            "INSERT INTO incidents(id,company_id,title,requester,priority,status,assignee,updated) VALUES (?,?,?,?,?,?,?,?)",
            values,
        )
    return jsonify(id=incident_id, title=values[2], requester=values[3], priority=values[4], status=values[5], assignee=values[6], updated=values[7]), 201


@app.route("/api/incidents/<incident_id>", methods=["PUT"])
@login_required
def incident(incident_id):
    cid = company_id()
    data = request.get_json(silent=True) or {}
    with db() as con:
        if con.execute("SELECT 1 FROM incidents WHERE id=? AND company_id=?", (incident_id, cid)).fetchone() is None:
            return jsonify(error="Incident not found"), 404
        con.execute(
            "UPDATE incidents SET title=?,requester=?,priority=?,status=?,assignee=?,updated=? WHERE id=? AND company_id=?",
            (data.get("title"), data.get("requester"), data.get("priority"), data.get("status"), data.get("assignee"), data.get("updated", "Just now"), incident_id, cid),
        )
        row = con.execute("SELECT * FROM incidents WHERE id=? AND company_id=?", (incident_id, cid)).fetchone()
    return jsonify(dict(row))


@app.route("/api/controls", methods=["PUT"])
@login_required
def controls():
    import json
    data = request.get_json(silent=True) or {}
    items = data.get("controls")
    if not isinstance(items, list):
        return jsonify(error="controls must be a list"), 400
    with db() as con:
        con.execute(
            "INSERT INTO controls(company_id,data) VALUES (?,?) ON CONFLICT(company_id) DO UPDATE SET data=excluded.data",
            (company_id(), json.dumps(items)),
        )
    return jsonify(controls=items)


@app.route("/api/reset", methods=["POST"])
@login_required
def reset_workspace():
    cid = company_id()
    with db() as con:
        con.execute("DELETE FROM assets WHERE company_id = ?", (cid,))
        con.execute("DELETE FROM incidents WHERE company_id = ?", (cid,))
        con.execute("DELETE FROM controls WHERE company_id = ?", (cid,))
        seed_workspace(con, cid)
    return jsonify(status="reset")


@app.route("/health")
def health():
    return jsonify(status="ok")


init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
