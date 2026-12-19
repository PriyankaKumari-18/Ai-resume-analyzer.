"""Optional, local, score-only history. No resume or contact details are saved."""
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parent / 'history.db'


def initialize(conn):
    conn.execute('''CREATE TABLE IF NOT EXISTS analyses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT NOT NULL,
        score REAL NOT NULL,
        skill_coverage REAL,
        text_similarity REAL NOT NULL,
        matched_count INTEGER NOT NULL,
        missing_count INTEGER NOT NULL
    )''')


def save_analysis(result, path=DB_PATH):
    with sqlite3.connect(path) as conn:
        initialize(conn)
        conn.execute('''INSERT INTO analyses (created_at, score, skill_coverage,
            text_similarity, matched_count, missing_count) VALUES (?, ?, ?, ?, ?, ?)''',
            (datetime.now(timezone.utc).isoformat(timespec='seconds'), result['score'],
             result['skill_coverage'], result['text_similarity'],
             len(result['matched_skills']), len(result['missing_skills'])))


def get_history(path=DB_PATH):
    with sqlite3.connect(path) as conn:
        initialize(conn)
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute('SELECT * FROM analyses ORDER BY id DESC LIMIT 100')]


def clear_history(path=DB_PATH):
    with sqlite3.connect(path) as conn:
        initialize(conn)
        conn.execute('DELETE FROM analyses')
