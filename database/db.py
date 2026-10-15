"""Small, parameterized SQLite data layer with safe schema initialization."""
from __future__ import annotations
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_DB_PATH = str(BASE_DIR / "database" / "careeros.db")
DB_PATH = DEFAULT_DB_PATH


def set_db_path(path: str):
    global DB_PATH
    DB_PATH = path


def get_db():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA busy_timeout = 15000")
    return conn


def init_db(path: str | None = None):
    if path:
        set_db_path(path)
    with get_db() as conn:
        conn.executescript(SCHEMA)
        _migrate_columns(conn)

def _migrate_columns(conn):
    # Lightweight forward-compatible migration for databases created by older CareerOS builds.
    names = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name IN ('users','profiles','resume_analyses')").fetchall()]
    tables = {n: {c[1] for c in conn.execute(f'PRAGMA table_info({n})').fetchall()} for n in names}
    additions = {
        'users': [('role', "TEXT NOT NULL DEFAULT 'student'"), ('last_login_at','TEXT')],
        'profiles': [('target_role','TEXT'), ('updated_at','TEXT')],
        'resume_analyses': [('original_filename','TEXT')],
    }
    for table, cols in additions.items():
        for name, definition in cols:
            if table in tables and name not in tables[table]:
                conn.execute(f'ALTER TABLE {table} ADD COLUMN {name} {definition}')
    conn.commit()


def fetch_one(sql, params=()):
    with get_db() as conn:
        return conn.execute(sql, params).fetchone()


def fetch_all(sql, params=()):
    with get_db() as conn:
        return conn.execute(sql, params).fetchall()


def execute(sql, params=()):
    with get_db() as conn:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.lastrowid

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id TEXT UNIQUE NOT NULL,
 name TEXT NOT NULL,
 email TEXT UNIQUE NOT NULL,
 password_hash TEXT NOT NULL,
 role TEXT NOT NULL DEFAULT 'student' CHECK(role='student'),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 last_login_at TEXT
);
CREATE TABLE IF NOT EXISTS profiles (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id INTEGER UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 cgpa REAL, internships INTEGER, projects INTEGER, certifications INTEGER,
 aptitude_score INTEGER, soft_skills REAL, extracurricular TEXT,
 placement_training TEXT, ssc_marks REAL, hsc_marks REAL,
 target_role TEXT, updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS resume_analyses (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 original_filename TEXT,
 job_description TEXT NOT NULL,
 result_json TEXT NOT NULL,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS placement_predictions (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id INTEGER UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 result_json TEXT NOT NULL,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS roadmap_progress (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 task_key TEXT NOT NULL,
 completed INTEGER NOT NULL DEFAULT 0,
 updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 UNIQUE(user_id, task_key)
);
CREATE TABLE IF NOT EXISTS readiness_snapshots (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 score REAL NOT NULL, source TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS audit_logs (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id INTEGER,
 event TEXT NOT NULL,
 metadata_json TEXT,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_resume_user_created ON resume_analyses(user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_audit_user_created ON audit_logs(user_id, created_at DESC);
"""
