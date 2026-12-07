#!/usr/bin/env python3
"""Local-only DecisionAI MVP API backed by SQLite and synthetic pilot fixtures."""

from __future__ import annotations

import json
import os
import sqlite3
import sys
import threading
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse


ROOT = Path(__file__).resolve().parent
DB_PATH = Path(os.environ.get("DECISIONAI_DB", ROOT / "decisionai_local.sqlite3"))
HOST = os.environ.get("DECISIONAI_HOST", "127.0.0.1")
PORT = int(os.environ.get("DECISIONAI_PORT", "8765"))
DB_LOCK = threading.RLock()
APPROVED_REVIEW_DISPOSITIONS = {
    "Need more evidence",
    "Potential issue confirmed — follow up",
    "No additional follow-up from this screen",
    "Escalate for underwriting judgment",
}
FEEDBACK_CATEGORIES = {
    "incorrect data",
    "incorrect rule/check",
    "insufficient explanation",
    "not actionable",
}

LOANS = [
    {"id":"LN-48291","name":"Avery Bennett","initials":"AB","product":"Conventional · Purchase","amount":"$428,000","close":"Jun 18","closeIn":3,"lock":"Jun 21","lockIn":6,"risk":"Critical","score":87,"confidence":"High","blocker":"Income verification","owner":"M. Chen","ownerInitials":"MC","team":"Processing","updated":"12 min ago","status":"Processing","issues":["Employment verification outstanding","Paystub evidence not refreshed"],"check":"Human review required","program":"Fannie Mae · Standard","quality":"Current","actions":2,"branch":"North"},
    {"id":"LN-48307","name":"Noah Williams","initials":"NW","product":"Conventional · Purchase","amount":"$365,500","close":"Jun 20","closeIn":5,"lock":"Jun 27","lockIn":12,"risk":"High","score":76,"confidence":"Medium","blocker":"Unresolved conditions","owner":"R. Patel","ownerInitials":"RP","team":"Underwriting","updated":"38 min ago","status":"Underwriting","issues":["Condition open for 6 days","Bank statement page missing"],"check":"Potential issue","program":"Freddie Mac · Home Possible","quality":"Current","actions":1,"branch":"North"},
    {"id":"LN-48144","name":"Mia Thompson","initials":"MT","product":"Conventional · Refinance","amount":"$512,000","close":"Jun 24","closeIn":9,"lock":"Jul 02","lockIn":17,"risk":"High","score":71,"confidence":"High","blocker":"Title review","owner":"J. Ortiz","ownerInitials":"JO","team":"Closing","updated":"1 hr ago","status":"Closing prep","issues":["Title commitment needs review"],"check":"No potential issue identified","program":"Fannie Mae · Standard","quality":"Current","actions":1,"branch":"South"},
    {"id":"LN-48418","name":"Ethan Parker","initials":"EP","product":"Conventional · Purchase","amount":"$298,000","close":"Jun 25","closeIn":10,"lock":"Jun 30","lockIn":15,"risk":"Medium","score":58,"confidence":"Medium","blocker":"Appraisal status","owner":"K. Lewis","ownerInitials":"KL","team":"Processing","updated":"2 hrs ago","status":"Processing","issues":["Appraisal update pending"],"check":"Insufficient data","program":"Freddie Mac · Standard","quality":"1 field stale","actions":1,"branch":"East"},
    {"id":"LN-48092","name":"Isla Morgan","initials":"IM","product":"Conventional · Purchase","amount":"$390,000","close":"Jun 28","closeIn":13,"lock":"Jul 05","lockIn":20,"risk":"Medium","score":52,"confidence":"High","blocker":"Borrower documents","owner":"M. Chen","ownerInitials":"MC","team":"Processing","updated":"3 hrs ago","status":"Processing","issues":["Updated asset statement requested"],"check":"No potential issue identified","program":"Fannie Mae · Standard","quality":"Current","actions":1,"branch":"West"},
    {"id":"LN-47981","name":"Lucas Reed","initials":"LR","product":"Conventional · Purchase","amount":"$342,000","close":"Jul 01","closeIn":16,"lock":"Jul 08","lockIn":23,"risk":"Low","score":28,"confidence":"High","blocker":"None identified","owner":"A. Brooks","ownerInitials":"AB","team":"Processing","updated":"4 hrs ago","status":"Clear to close","issues":["No active blocker"],"check":"No potential issue identified","program":"Freddie Mac · Standard","quality":"Current","actions":0,"branch":"Central"},
    {"id":"LN-47830","name":"Harper Scott","initials":"HS","product":"Conventional · Refinance","amount":"$276,000","close":"Jul 03","closeIn":18,"lock":"Jul 10","lockIn":25,"risk":"Low","score":22,"confidence":"High","blocker":"None identified","owner":"R. Patel","ownerInitials":"RP","team":"Underwriting","updated":"Yesterday","status":"Approved","issues":["No active blocker"],"check":"No potential issue identified","program":"Fannie Mae · Standard","quality":"Current","actions":0,"branch":"Central"},
]

ACTIONS = [
    {"id":"ACT-1092","loan":"LN-48291","title":"Complete employment verification","detail":"Close in 3 days · income evidence gap","owner":"M. Chen","due":"Today, 2:00 PM","priority":"Critical","status":"Open"},
    {"id":"ACT-1088","loan":"LN-48307","title":"Review outstanding condition","detail":"Condition has been open for 6 days","owner":"R. Patel","due":"Today, 4:00 PM","priority":"High","status":"Open"},
    {"id":"ACT-1082","loan":"LN-48144","title":"Resolve title commitment review","detail":"Closing prep · title clearance pending","owner":"J. Ortiz","due":"Tomorrow","priority":"High","status":"In progress"},
    {"id":"ACT-1074","loan":"LN-48418","title":"Refresh appraisal status","detail":"Source data is stale · confirm latest status","owner":"K. Lewis","due":"Tomorrow","priority":"Medium","status":"Open"},
]

REVIEWS = [
    {"id":"REV-204","loan":"LN-48291","title":"Employment evidence needs review","detail":"Income verification is outstanding; source freshness confirmed.","trigger":"Evidence gap","source":"Fannie Mae · Standard","age":"18 min"},
    {"id":"REV-198","loan":"LN-48307","title":"Potential guideline issue","detail":"Condition and asset evidence may conflict; validate supporting pages.","trigger":"Potential deviation","source":"Freddie Mac · Home Possible","age":"1 hr"},
    {"id":"REV-187","loan":"LN-48418","title":"Scenario check not completed","detail":"Appraisal status is stale; automated screening paused pending refresh.","trigger":"Stale data","source":"Freddie Mac · Standard","age":"3 hrs"},
]

CHECKS = [
    {"loan":"LN-48291","name":"Income evidence completeness","gse":"Fannie Mae · Standard","state":"Human review required","style":"warn","evidence":"2 of 3 expected items linked","version":"Pilot check v0.3 · sample only"},
    {"loan":"LN-48307","name":"Asset documentation screen","gse":"Freddie Mac · Home Possible","state":"Potential issue","style":"bad","evidence":"Statement page missing · 1 condition open","version":"Pilot check v0.2 · sample only"},
    {"loan":"LN-48144","name":"Loan file completeness","gse":"Fannie Mae · Standard","state":"No potential issue identified","style":"good","evidence":"Required pilot evidence references present","version":"Pilot check v0.3 · sample only"},
    {"loan":"LN-48418","name":"Collateral status screen","gse":"Freddie Mac · Standard","state":"Insufficient data","style":"blue","evidence":"Appraisal status has not refreshed","version":"Not evaluated on stale input"},
    {"loan":"LN-48092","name":"Asset documentation screen","gse":"Fannie Mae · Standard","state":"No potential issue identified","style":"good","evidence":"Evidence references available","version":"Pilot check v0.3 · sample only"},
]

DEFAULT_SETTINGS = {
    "gse_screening_enabled": False,
    "human_review_required": True,
    "los_writeback_enabled": False,
    "underwriting_approval_required": True,
    "immutable_history": True,
    "freshness_required": True,
    "close_window_days": None,
    "condition_sla_hours": None,
    "risk_thresholds": None,
    "routing": {},
}


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect():
    con = sqlite3.connect(DB_PATH, timeout=10)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    return con


@contextmanager
def db_session():
    con = connect()
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()


def audit(con, event_type, object_type, object_id=None, details=None, actor="local-demo-user"):
    con.execute(
        "INSERT INTO audit_events(id, actor, event_type, object_type, object_id, details, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (str(uuid.uuid4()), actor, event_type, object_type, object_id, json.dumps(details or {}, ensure_ascii=False), now()),
    )


def initialize_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with DB_LOCK, db_session() as con:
        con.executescript("""
            CREATE TABLE IF NOT EXISTS loans (
                id TEXT PRIMARY KEY, payload TEXT NOT NULL, updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS actions (
                id TEXT PRIMARY KEY, loan_id TEXT NOT NULL REFERENCES loans(id),
                title TEXT NOT NULL, detail TEXT NOT NULL, owner TEXT NOT NULL,
                due TEXT NOT NULL, priority TEXT NOT NULL, status TEXT NOT NULL,
                created_at TEXT NOT NULL, updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS reviews (
                id TEXT PRIMARY KEY, loan_id TEXT NOT NULL REFERENCES loans(id),
                title TEXT NOT NULL, detail TEXT NOT NULL, trigger TEXT NOT NULL,
                source TEXT NOT NULL, age TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Pending',
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS review_dispositions (
                id TEXT PRIMARY KEY, review_id TEXT NOT NULL REFERENCES reviews(id),
                disposition TEXT NOT NULL, rationale TEXT NOT NULL, actor TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS feedback (
                id TEXT PRIMARY KEY, loan_id TEXT NOT NULL REFERENCES loans(id),
                result_type TEXT NOT NULL, category TEXT NOT NULL, note TEXT NOT NULL,
                actor TEXT NOT NULL, created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY, value TEXT NOT NULL, version INTEGER NOT NULL,
                updated_at TEXT NOT NULL, updated_by TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS integration_drafts (
                id TEXT PRIMARY KEY, system_role TEXT NOT NULL, system_name TEXT NOT NULL,
                data_scope TEXT NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS audit_events (
                id TEXT PRIMARY KEY, actor TEXT NOT NULL, event_type TEXT NOT NULL,
                object_type TEXT NOT NULL, object_id TEXT, details TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS schema_version (version INTEGER NOT NULL);
        """)
        for loan in LOANS:
            con.execute(
                "INSERT OR IGNORE INTO loans(id, payload, updated_at) VALUES (?, ?, ?)",
                (loan["id"], json.dumps(loan), now()),
            )
        for action in ACTIONS:
            con.execute(
                "INSERT OR IGNORE INTO actions(id, loan_id, title, detail, owner, due, priority, status, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (action["id"], action["loan"], action["title"], action["detail"], action["owner"], action["due"], action["priority"], action["status"], now(), now()),
            )
        for review in REVIEWS:
            con.execute(
                "INSERT OR IGNORE INTO reviews(id, loan_id, title, detail, trigger, source, age, status, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, 'Pending', ?)",
                (review["id"], review["loan"], review["title"], review["detail"], review["trigger"], review["source"], review["age"], now()),
            )
        for key, value in DEFAULT_SETTINGS.items():
            con.execute(
                "INSERT OR IGNORE INTO settings(key, value, version, updated_at, updated_by) VALUES (?, ?, 1, ?, 'system')",
                (key, json.dumps(value), now()),
            )


def read_settings(con):
    rows = con.execute("SELECT key, value, version, updated_at, updated_by FROM settings").fetchall()
    return {
        row["key"]: {
            "value": json.loads(row["value"]),
            "version": row["version"],
            "updatedAt": row["updated_at"],
            "updatedBy": row["updated_by"],
        }
        for row in rows
    }


class APIError(Exception):
    def __init__(self, status, message):
        self.status = status
        self.message = message


class Handler(BaseHTTPRequestHandler):
    server_version = "DecisionAILocal/0.1"

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def send_json(self, status, payload):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def read_json(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise APIError(400, "Invalid content length")
        if length < 1 or length > 64_000:
            raise APIError(400, "Request body must be between 1 byte and 64 KB")
        try:
            payload = json.loads(self.rfile.read(length))
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise APIError(400, "Request body must be valid JSON")
        if not isinstance(payload, dict):
            raise APIError(400, "Request body must be a JSON object")
        return payload

    def do_POST(self):
        path = unquote(urlparse(self.path).path)
        try:
            payload = self.read_json()
            with DB_LOCK, db_session() as con:
                if path == "/api/actions":
                    loan_id = str(payload.get("loan", "")).strip()
                    title = str(payload.get("title", "")).strip()
                    owner = str(payload.get("owner", "")).strip()
                    due = str(payload.get("due", "")).strip()
                    loan_row = con.execute("SELECT payload FROM loans WHERE id=?", (loan_id,)).fetchone()
                    if not loan_row:
                        raise APIError(422, "A valid loan ID is required")
                    if not title or len(title) > 160:
                        raise APIError(422, "Action title is required and must be 160 characters or fewer")
                    if not owner or len(owner) > 100 or not due or len(due) > 80:
                        raise APIError(422, "A valid owner and due date are required")
                    detail = str(payload.get("detail", "")).strip()[:500]
                    priority = str(payload.get("priority", "Medium"))
                    if priority not in {"Critical", "High", "Medium", "Low"}:
                        raise APIError(422, "Priority must be Critical, High, Medium, or Low")
                    action_id = "ACT-" + uuid.uuid4().hex[:8].upper()
                    timestamp = now()
                    con.execute(
                        "INSERT INTO actions VALUES (?, ?, ?, ?, ?, ?, ?, 'Open', ?, ?)",
                        (action_id, loan_id, title, detail, owner, due, priority, timestamp, timestamp),
                    )
                    audit(con, "action.created", "action", action_id, {"loan": loan_id, "owner": owner})
                    con.commit()
                    row = con.execute("SELECT * FROM actions WHERE id=?", (action_id,)).fetchone()
                    return self.send_json(201, self.action_dict(row))
                if path.startswith("/api/reviews/") and path.endswith("/disposition"):
                    review_id = path.split("/")[-2]
                    disposition = str(payload.get("disposition", "")).strip()
                    rationale = str(payload.get("rationale", "")).strip()
                    actor = str(payload.get("actor", "local-demo-user")).strip()[:100]
                    review = con.execute("SELECT * FROM reviews WHERE id=?", (review_id,)).fetchone()
                    if not review:
                        raise APIError(404, "Review case not found")
                    if review["status"] != "Pending":
                        raise APIError(409, "Review case already has a disposition")
                    if disposition not in APPROVED_REVIEW_DISPOSITIONS:
                        raise APIError(422, "Select a valid reviewer disposition")
                    if len(rationale) > 2000:
                        raise APIError(422, "Review rationale must be 2,000 characters or fewer")
                    record_id = str(uuid.uuid4())
                    con.execute(
                        "INSERT INTO review_dispositions VALUES (?, ?, ?, ?, ?, ?)",
                        (record_id, review_id, disposition, rationale, actor, now()),
                    )
                    con.execute("UPDATE reviews SET status='Disposition recorded' WHERE id=?", (review_id,))
                    audit(con, "review.disposition_recorded", "review", review_id, {"disposition": disposition, "rationale": rationale}, actor)
                    con.commit()
                    return self.send_json(201, {
                        "id": record_id, "reviewId": review_id, "loan": review["loan_id"],
                        "disposition": disposition, "rationale": rationale, "actor": actor,
                    })
                if path == "/api/feedback":
                    loan_id = str(payload.get("loan", "")).strip()
                    category = str(payload.get("category", "")).strip().lower()
                    note = str(payload.get("note", "")).strip()
                    result_type = str(payload.get("resultType", "risk")).strip()[:40]
                    if not con.execute("SELECT 1 FROM loans WHERE id=?", (loan_id,)).fetchone():
                        raise APIError(422, "A valid loan ID is required")
                    if category not in FEEDBACK_CATEGORIES:
                        raise APIError(422, "Select a valid feedback category")
                    if len(note) > 2000:
                        raise APIError(422, "Feedback note must be 2,000 characters or fewer")
                    feedback_id = str(uuid.uuid4())
                    con.execute(
                        "INSERT INTO feedback VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (feedback_id, loan_id, result_type, category, note, "local-demo-user", now()),
                    )
                    audit(con, "feedback.submitted", "loan_result", loan_id, {"category": category})
                    con.commit()
                    return self.send_json(201, {"id": feedback_id, "loan": loan_id, "category": category, "recorded": True})
                if path == "/api/integration-drafts":
                    role = str(payload.get("role", "")).strip()
                    name = str(payload.get("name", "")).strip()
                    data_scope = str(payload.get("dataScope", "")).strip()
                    if role not in {"LOS", "DMS"}:
                        raise APIError(422, "System role must be LOS or DMS")
                    if not name or len(name) > 120 or len(data_scope) > 2000:
                        raise APIError(422, "System name is required and the data scope must be 2,000 characters or fewer")
                    draft_id = str(uuid.uuid4())
                    timestamp = now()
                    con.execute(
                        "INSERT INTO integration_drafts VALUES (?, ?, ?, ?, 'Draft — not connected', ?)",
                        (draft_id, role, name, data_scope, timestamp),
                    )
                    audit(con, "integration.draft_created", "integration_draft", draft_id, {"role": role, "name": name})
                    con.commit()
                    return self.send_json(201, {"id": draft_id, "role": role, "name": name, "dataScope": data_scope, "status": "Draft — not connected"})
            return self.send_json(404, {"error": "Not found"})
        except APIError as error:
            return self.send_json(error.status, {"error": error.message})
        except sqlite3.Error:
            self.log_error("Database error")
            return self.send_json(500, {"error": "Database operation failed"})

    def do_PATCH(self):
        path = unquote(urlparse(self.path).path)
        try:
            payload = self.read_json()
            with DB_LOCK, db_session() as con:
                if path.startswith("/api/actions/"):
                    action_id = path.rsplit("/", 1)[-1]
                    row = con.execute("SELECT * FROM actions WHERE id=?", (action_id,)).fetchone()
                    if not row:
                        raise APIError(404, "Action not found")
                    status = str(payload.get("status", "")).strip()
                    if status not in {"Open", "In progress", "Resolved", "Reopened"}:
                        raise APIError(422, "Invalid action status")
                    owner = str(payload.get("owner", row["owner"])).strip()
                    due = str(payload.get("due", row["due"])).strip()
                    if not owner or not due:
                        raise APIError(422, "Owner and due date are required")
                    previous = row["status"]
                    con.execute(
                        "UPDATE actions SET status=?, owner=?, due=?, updated_at=? WHERE id=?",
                        (status, owner, due, now(), action_id),
                    )
                    audit(con, "action.status_changed", "action", action_id, {"from": previous, "to": status, "owner": owner})
                    con.commit()
                    return self.send_json(200, self.action_dict(con.execute("SELECT * FROM actions WHERE id=?", (action_id,)).fetchone()))
                if path == "/api/settings":
                    updates = payload.get("values")
                    if not isinstance(updates, dict) or not updates:
                        raise APIError(422, "Settings values must be a non-empty object")
                    for key, value in updates.items():
                        if key not in DEFAULT_SETTINGS:
                            raise APIError(422, f"Setting is not configurable: {key}")
                        if key in {"gse_screening_enabled", "los_writeback_enabled"} and value is True:
                            raise APIError(409, f"{key} cannot be enabled in the local MVP")
                        if key in {"human_review_required", "freshness_required"} and value is False:
                            raise APIError(409, f"{key} is a required safety guardrail")
                        if key in {"close_window_days", "condition_sla_hours"}:
                            if value is not None and (not isinstance(value, int) or value < 0 or value > 365):
                                raise APIError(422, f"{key} must be an integer from 0 to 365 or null")
                        if key.endswith("_enabled") or key in {"human_review_required", "underwriting_approval_required", "immutable_history", "freshness_required"}:
                            if not isinstance(value, bool):
                                raise APIError(422, f"{key} must be boolean")
                        current = con.execute("SELECT version, value FROM settings WHERE key=?", (key,)).fetchone()
                        before = json.loads(current["value"]) if current else None
                        version = (current["version"] + 1) if current else 1
                        con.execute(
                            "INSERT INTO settings(key, value, version, updated_at, updated_by) VALUES (?, ?, ?, ?, 'local-demo-user') "
                            "ON CONFLICT(key) DO UPDATE SET value=excluded.value, version=excluded.version, updated_at=excluded.updated_at, updated_by=excluded.updated_by",
                            (key, json.dumps(value), version, now()),
                        )
                        audit(con, "configuration.changed", "setting", key, {"from": before, "to": value, "version": version})
                    con.commit()
                    return self.send_json(200, {"items": read_settings(con)})
            return self.send_json(404, {"error": "Not found"})
        except APIError as error:
            return self.send_json(error.status, {"error": error.message})
        except sqlite3.Error:
            self.log_error("Database error")
            return self.send_json(500, {"error": "Database operation failed"})

    @staticmethod
    def action_dict(row):
        return {
            "id": row["id"], "loan": row["loan_id"], "title": row["title"], "detail": row["detail"],
            "owner": row["owner"], "due": row["due"], "priority": row["priority"],
            "status": row["status"], "createdAt": row["created_at"], "updatedAt": row["updated_at"],
        }

    @staticmethod
    def review_dict(row):
        return {
            "id": row["id"], "loan": row["loan_id"], "title": row["title"], "detail": row["detail"],
            "trigger": row["trigger"], "source": row["source"], "age": row["age"], "status": row["status"],
        }

    def log_error(self, label):
        sys.stderr.write(f"{label} for {self.command} {self.path}\n")

    def do_OPTIONS(self):
        self.send_response(405)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_HEAD(self):
        path = urlparse(self.path).path
        if path == "/" or path == "/DecisionAI_Clickthrough.html":
            target = ROOT / "DecisionAI_Clickthrough.html"
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(target.stat().st_size))
            self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

    def do_PUT(self):
        self.send_json(405, {"error": "Use PATCH for supported updates"})

    def do_DELETE(self):
        self.send_json(405, {"error": "Deletion is not supported by this local pilot MVP"})

    def do_GET(self):
        path = unquote(urlparse(self.path).path)
        if path == "/" or path == "/DecisionAI_Clickthrough.html":
            target = ROOT / "DecisionAI_Clickthrough.html"
            try:
                raw = target.read_bytes()
            except OSError:
                return self.send_json(500, {"error": "Prototype UI is unavailable"})
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)
            return
        # Delegate API routes to the API handler implementation.
        self._get_api(path)

    def _get_api(self, path):
        try:
            with DB_LOCK, db_session() as con:
                if path == "/api/health":
                    return self.send_json(200, {"ok": True, "mode": "local-demo", "database": DB_PATH.name})
                if path == "/api/loans":
                    rows = con.execute("SELECT payload FROM loans ORDER BY id").fetchall()
                    return self.send_json(200, {"items": [json.loads(row["payload"]) for row in rows]})
                if path.startswith("/api/loans/"):
                    loan_id = path.rsplit("/", 1)[-1]
                    row = con.execute("SELECT payload FROM loans WHERE id=?", (loan_id,)).fetchone()
                    if not row:
                        raise APIError(404, "Loan not found")
                    audit(con, "loan.viewed", "loan", loan_id)
                    return self.send_json(200, json.loads(row["payload"]))
                if path == "/api/actions":
                    rows = con.execute("SELECT * FROM actions ORDER BY created_at DESC").fetchall()
                    return self.send_json(200, {"items": [self.action_dict(row) for row in rows]})
                if path == "/api/reviews":
                    rows = con.execute("SELECT * FROM reviews WHERE status='Pending' ORDER BY created_at").fetchall()
                    return self.send_json(200, {"items": [self.review_dict(row) for row in rows]})
                if path == "/api/guideline-checks":
                    return self.send_json(200, {"items": CHECKS, "mode": "sample-only", "ruleExecutionEnabled": False})
                if path == "/api/integrations":
                    drafts = con.execute("SELECT id, system_role, system_name, data_scope, status, created_at FROM integration_drafts ORDER BY created_at DESC").fetchall()
                    return self.send_json(200, {
                        "items": [
                            {"id": row["id"], "role": row["system_role"], "name": row["system_name"],
                             "dataScope": row["data_scope"], "status": row["status"], "createdAt": row["created_at"]}
                            for row in drafts
                        ],
                        "connectorsConfigured": False, "writebackEnabled": False,
                    })
                if path == "/api/settings":
                    return self.send_json(200, {"items": read_settings(con)})
                if path == "/api/audit":
                    rows = con.execute("SELECT actor, event_type, object_type, object_id, details, created_at FROM audit_events ORDER BY created_at DESC LIMIT 100").fetchall()
                    return self.send_json(200, {"items": [
                        {"actor": r["actor"], "event": r["event_type"], "objectType": r["object_type"], "objectId": r["object_id"], "details": json.loads(r["details"]), "createdAt": r["created_at"]}
                        for r in rows
                    ]})
                if path == "/api/reports":
                    return self.send_json(200, {"ready": False, "reason": "Pilot cohort, baseline, measurement window, and lender-approved data are not configured.", "observedOutcomes": None, "estimatedExposure": None})
            return self.send_json(404, {"error": "Not found"})
        except APIError as error:
            return self.send_json(error.status, {"error": error.message})
        except sqlite3.Error:
            self.log_error("Database error")
            return self.send_json(500, {"error": "Database operation failed"})


def main():
    initialize_db()
    if HOST not in {"127.0.0.1", "localhost", "::1"}:
        raise SystemExit("Local MVP refuses non-loopback binding. Configure production security before exposing it.")
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"DecisionAI local MVP: http://{HOST}:{PORT}/", flush=True)
    print(f"SQLite database: {DB_PATH}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
