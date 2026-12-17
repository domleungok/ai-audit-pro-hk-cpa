"""SQLite persistence layer for AI-APM engagements and evidence files."""
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
DB_PATH = DATA_DIR / "ai_apm.db"
EVIDENCE_DIR = DATA_DIR / "evidence"


def get_conn() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS engagements (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            data_json TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS evidence_docs (
            id TEXT PRIMARY KEY,
            engagement_id TEXT NOT NULL,
            doc_type TEXT NOT NULL,
            wp_ref TEXT NOT NULL,
            row_id TEXT,
            filename TEXT NOT NULL,
            file_path TEXT NOT NULL,
            extracted_json TEXT NOT NULL,
            highlights_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def list_engagements() -> list[dict]:
    conn = get_conn()
    rows = conn.execute(
        "SELECT id, title, updated_at, data_json FROM engagements ORDER BY CASE WHEN id='demo-client-a-draft' THEN 0 WHEN id='demo-client-a-sub1' THEN 1 WHEN id='demo-client-a-golden' THEN 2 WHEN id='pacific-harbour-fy26-scratch' THEN 3 ELSE 4 END, updated_at DESC"
    ).fetchall()
    conn.close()
    res = []
    for r in rows:
        d = json.loads(r["data_json"])
        meta = d.get("meta", {})
        res.append(
            {
                "id": r["id"],
                "title": r["title"],
                "client_name": meta.get("client_name", r["title"]),
                "client_short": meta.get("client_short", r["title"][:28]),
                "ird_file_no": meta.get("ird_file_no", ""),
                "year_ended": meta.get("year_ended", ""),
                "status": meta.get("status", "Draft"),
                "group_name": meta.get("group_name", "Standalone Clients"),
                "entity_type": meta.get("entity_type", "Standalone"),
                "parent_engagement_id": meta.get("parent_engagement_id"),
                "ownership_pct": meta.get("ownership_pct", 100.0),
                "jurisdiction": meta.get("jurisdiction", "Hong Kong SAR"),
                "tax_code": meta.get("tax_code", "D-Code"),
                "has_connected_s1": bool(d.get("a2", {}).get("has_connected_entities_s1", False)),
                "updated_at": r["updated_at"],
            }
        )
    return res


def get_engagement(eng_id: str) -> Optional[dict]:
    conn = get_conn()
    row = conn.execute("SELECT id, title, data_json, updated_at FROM engagements WHERE id = ?", (eng_id,)).fetchone()
    conn.close()
    if not row:
        return None
    return {
        "id": row["id"],
        "title": row["title"],
        "data": json.loads(row["data_json"]),
        "updated_at": row["updated_at"],
    }


def save_engagement(eng_id: str, title: str, data: dict):
    now = datetime.now(timezone.utc).isoformat()
    conn = get_conn()
    conn.execute(
        """
        INSERT INTO engagements (id, title, data_json, updated_at)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET title=excluded.title, data_json=excluded.data_json, updated_at=excluded.updated_at
        """,
        (eng_id, title, json.dumps(data, ensure_ascii=False), now),
    )
    conn.commit()
    conn.close()


def save_evidence_doc(
    ev_id: str,
    engagement_id: str,
    doc_type: str,
    wp_ref: str,
    row_id: Optional[str],
    filename: str,
    file_path: str,
    extracted: dict,
    highlights: list[dict],
):
    now = datetime.now(timezone.utc).isoformat()
    conn = get_conn()
    conn.execute(
        """
        INSERT INTO evidence_docs
        (id, engagement_id, doc_type, wp_ref, row_id, filename, file_path, extracted_json, highlights_json, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            doc_type=excluded.doc_type,
            wp_ref=excluded.wp_ref,
            row_id=excluded.row_id,
            filename=excluded.filename,
            file_path=excluded.file_path,
            extracted_json=excluded.extracted_json,
            highlights_json=excluded.highlights_json
        """,
        (
            ev_id,
            engagement_id,
            doc_type,
            wp_ref,
            row_id,
            filename,
            file_path,
            json.dumps(extracted, ensure_ascii=False),
            json.dumps(highlights, ensure_ascii=False),
            now,
        ),
    )
    conn.commit()
    conn.close()


def get_evidence_doc(ev_id: str) -> Optional[dict]:
    conn = get_conn()
    row = conn.execute("SELECT * FROM evidence_docs WHERE id = ?", (ev_id,)).fetchone()
    conn.close()
    if not row:
        return None
    return {
        "id": row["id"],
        "engagement_id": row["engagement_id"],
        "doc_type": row["doc_type"],
        "wp_ref": row["wp_ref"],
        "row_id": row["row_id"],
        "filename": row["filename"],
        "file_path": row["file_path"],
        "extracted": json.loads(row["extracted_json"]),
        "highlights": json.loads(row["highlights_json"]),
        "created_at": row["created_at"],
    }


def list_evidence_for_engagement(engagement_id: str) -> list[dict]:
    conn = get_conn()
    rows = conn.execute("SELECT * FROM evidence_docs WHERE engagement_id = ?", (engagement_id,)).fetchall()
    conn.close()
    return [
        {
            "id": r["id"],
            "engagement_id": r["engagement_id"],
            "doc_type": r["doc_type"],
            "wp_ref": r["wp_ref"],
            "row_id": r["row_id"],
            "filename": r["filename"],
            "extracted": json.loads(r["extracted_json"]),
            "highlights": json.loads(r["highlights_json"]),
        }
        for r in rows
    ]
