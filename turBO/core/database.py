import sqlite3
import json
import os
from contextlib import contextmanager
from pathlib import Path
from typing import Generator, Optional, Any


SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT,
    status TEXT DEFAULT 'todo',
    priority INTEGER DEFAULT 0,
    due_date TEXT,
    tags TEXT,
    created_at TEXT NOT NULL,
    completed_at TEXT,
    reminder_at TEXT,
    is_recurring INTEGER DEFAULT 0,
    recurrence_rule TEXT
);

CREATE TABLE IF NOT EXISTS notes (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    content TEXT,
    tags TEXT,
    is_favorite INTEGER DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS goals (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT,
    target_date TEXT,
    progress REAL DEFAULT 0,
    category TEXT,
    milestones TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS movies (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    year INTEGER,
    tmdb_id INTEGER,
    rating REAL,
    status TEXT,
    review TEXT,
    tags TEXT,
    poster_path TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS songs (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    artist TEXT,
    album TEXT,
    genre TEXT,
    rating REAL,
    status TEXT,
    lyrics_snippet TEXT,
    lastfm_mbid TEXT,
    cover_path TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS shayri (
    id TEXT PRIMARY KEY,
    content TEXT NOT NULL,
    language TEXT,
    mood TEXT,
    tags TEXT,
    is_favorite INTEGER DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS journal (
    id TEXT PRIMARY KEY,
    date TEXT NOT NULL,
    content TEXT,
    mood TEXT,
    tags TEXT,
    is_private INTEGER DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT
);

CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
CREATE INDEX IF NOT EXISTS idx_tasks_due ON tasks(due_date);
CREATE INDEX IF NOT EXISTS idx_tasks_reminder ON tasks(reminder_at);
CREATE INDEX IF NOT EXISTS idx_notes_tags ON notes(tags);
CREATE INDEX IF NOT EXISTS idx_journal_date ON journal(date);
CREATE INDEX IF NOT EXISTS idx_movies_status ON movies(status);
CREATE INDEX IF NOT EXISTS idx_songs_status ON songs(status);
"""


class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._conn: Optional[sqlite3.Connection] = None
        self._init_db()

    def _init_db(self):
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        with self._get_conn() as conn:
            conn.executescript(SCHEMA)
            conn.commit()

    def _get_conn(self) -> sqlite3.Connection:
        if self._conn is None:
            self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA foreign_keys = ON")
            self._conn.execute("PRAGMA journal_mode = WAL")
        return self._conn

    @contextmanager
    def get_cursor(self) -> Generator[sqlite3.Cursor, None, None]:
        conn = self._get_conn()
        cursor = conn.cursor()
        try:
            yield cursor
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        with self.get_cursor() as cur:
            return cur.execute(query, params)

    def fetchone(self, query: str, params: tuple = ()) -> Optional[dict]:
        with self.get_cursor() as cur:
            cur.execute(query, params)
            row = cur.fetchone()
            return dict(row) if row else None

    def fetchall(self, query: str, params: tuple = ()) -> list[dict]:
        with self.get_cursor() as cur:
            cur.execute(query, params)
            return [dict(row) for row in cur.fetchall()]

    def insert(self, table: str, data: dict) -> str:
        cols = ', '.join(data.keys())
        placeholders = ', '.join(['?'] * len(data))
        with self.get_cursor() as cur:
            cur.execute(f"INSERT INTO {table} ({cols}) VALUES ({placeholders})", tuple(data.values()))
            return cur.lastrowid

    def update(self, table: str, data: dict, where: str, where_params: tuple) -> int:
        set_clause = ', '.join([f"{k} = ?" for k in data.keys()])
        with self.get_cursor() as cur:
            cur.execute(f"UPDATE {table} SET {set_clause} WHERE {where}", tuple(data.values()) + where_params)
            return cur.rowcount

    def delete(self, table: str, where: str, where_params: tuple) -> int:
        with self.get_cursor() as cur:
            cur.execute(f"DELETE FROM {table} WHERE {where}", where_params)
            return cur.rowcount

    def get_setting(self, key: str, default: Any = None) -> Any:
        row = self.fetchone("SELECT value FROM settings WHERE key = ?", (key,))
        if row:
            try:
                return json.loads(row['value'])
            except json.JSONDecodeError:
                return row['value']
        return default

    def set_setting(self, key: str, value: Any) -> None:
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        self.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
            (key, str(value))
        )

    def close(self):
        if self._conn:
            self._conn.close()
            self._conn = None

    def vacuum(self):
        with self.get_cursor() as cur:
            cur.execute("VACUUM")

    def backup_to_json(self, backup_dir: str) -> str:
        from datetime import datetime
        Path(backup_dir).mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = Path(backup_dir) / f"turbo_backup_{timestamp}.json"

        data = {}
        tables = ['tasks', 'notes', 'goals', 'movies', 'songs', 'shayri', 'journal', 'settings']
        with self.get_cursor() as cur:
            for table in tables:
                cur.execute(f"SELECT * FROM {table}")
                data[table] = [dict(row) for row in cur.fetchall()]

        with open(backup_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return str(backup_file)

    def restore_from_json(self, backup_file: str) -> None:
        with open(backup_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        with self.get_cursor() as cur:
            for table, rows in data.items():
                if not rows:
                    continue
                cur.execute(f"DELETE FROM {table}")
                cols = rows[0].keys()
                placeholders = ', '.join(['?'] * len(cols))
                col_str = ', '.join(cols)
                for row in rows:
                    cur.execute(f"INSERT INTO {table} ({col_str}) VALUES ({placeholders})", tuple(row.values()))


_db_instance: Optional[Database] = None


def get_database(db_path: Optional[str] = None) -> Database:
    global _db_instance
    if _db_instance is None:
        if db_path is None:
            base_dir = Path(__file__).parent.parent
            db_path = str(base_dir / "data" / "turbo.db")
        _db_instance = Database(db_path)
    return _db_instance