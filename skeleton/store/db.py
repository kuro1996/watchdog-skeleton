"""Store: SQLite sederhana tanpa ORM.

Tabel:
- items: satu baris per sumber yang dipantau (domain faucet/bounty).
- verifications: tiap cek verify per item (append-only).
- scores: tiap hasil rubrik per item (append-only).

Semua tulis memakai parameter binding; tidak ada SQL yang dibangun dari
string input pengguna.
"""

import json
import os
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id TEXT PRIMARY KEY,
    domain TEXT NOT NULL,
    name TEXT NOT NULL,
    url TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'STALE',
    raw_json TEXT NOT NULL DEFAULT '{}',
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS verifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id TEXT NOT NULL REFERENCES items(id),
    check_name TEXT NOT NULL,
    outcome TEXT NOT NULL,
    evidence TEXT NOT NULL DEFAULT '',
    checked_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id TEXT NOT NULL REFERENCES items(id),
    total INTEGER NOT NULL,
    components_json TEXT NOT NULL DEFAULT '{}',
    verdict TEXT NOT NULL,
    scored_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_verifications_item
    ON verifications(item_id, checked_at);
CREATE INDEX IF NOT EXISTS idx_scores_item
    ON scores(item_id, scored_at);
"""


def connect(db_path):
    """Buka koneksi SQLite (buat direktori bila perlu) + terapkan skema."""
    parent = os.path.dirname(os.path.abspath(db_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    conn.commit()
    return conn


def upsert_item(conn, item_id, domain, name, url, status, raw, updated_at):
    """Simpan atau perbarui satu item. `raw` dict -> disimpan sebagai JSON."""
    conn.execute(
        """INSERT INTO items (id, domain, name, url, status, raw_json, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT(id) DO UPDATE SET
             domain=excluded.domain, name=excluded.name, url=excluded.url,
             status=excluded.status, raw_json=excluded.raw_json,
             updated_at=excluded.updated_at""",
        (item_id, domain, name, url, status, json.dumps(raw), updated_at),
    )
    conn.commit()


def record_verification(conn, item_id, check_name, outcome, evidence,
                        checked_at):
    conn.execute(
        """INSERT INTO verifications
           (item_id, check_name, outcome, evidence, checked_at)
           VALUES (?, ?, ?, ?, ?)""",
        (item_id, check_name, outcome, evidence, checked_at),
    )
    conn.commit()


def record_score(conn, item_id, total, components, verdict, scored_at):
    conn.execute(
        """INSERT INTO scores
           (item_id, total, components_json, verdict, scored_at)
           VALUES (?, ?, ?, ?, ?)""",
        (item_id, total, json.dumps(components), verdict, scored_at),
    )
    conn.commit()


def get_item(conn, item_id):
    row = conn.execute(
        "SELECT * FROM items WHERE id = ?", (item_id,)
    ).fetchone()
    return dict(row) if row else None


def list_items(conn, domain=None):
    if domain:
        rows = conn.execute(
            "SELECT * FROM items WHERE domain = ? ORDER BY id", (domain,)
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM items ORDER BY id").fetchall()
    return [dict(r) for r in rows]


def latest_verifications(conn, item_id):
    """Cek terbaru per nama cek untuk satu item."""
    rows = conn.execute(
        """SELECT v.* FROM verifications v
           INNER JOIN (
             SELECT check_name, MAX(checked_at) AS mx
             FROM verifications WHERE item_id = ? GROUP BY check_name
           ) latest
           ON v.check_name = latest.check_name AND v.checked_at = latest.mx
           WHERE v.item_id = ?""",
        (item_id, item_id),
    ).fetchall()
    return [dict(r) for r in rows]


def latest_score(conn, item_id):
    row = conn.execute(
        """SELECT * FROM scores WHERE item_id = ?
           ORDER BY scored_at DESC, id DESC LIMIT 1""",
        (item_id,),
    ).fetchone()
    if not row:
        return None
    result = dict(row)
    result["components"] = json.loads(result.pop("components_json"))
    return result


def item_detail(conn, item_id):
    """Item + verifikasi terbaru + skor terbaru (untuk API detail)."""
    item = get_item(conn, item_id)
    if item is None:
        return None
    item["raw"] = json.loads(item.pop("raw_json"))
    item["verifications"] = latest_verifications(conn, item_id)
    item["score"] = latest_score(conn, item_id)
    return item
