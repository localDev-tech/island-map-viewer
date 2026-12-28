"""Local demo ledger for non-monetary game points. No wallets or network calls."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path


class Ledger:
    def __init__(self, path):
        self.path = str(Path(path))
        with self.connection() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS drops (
                    id TEXT PRIMARY KEY, points INTEGER NOT NULL CHECK(points > 0));
                CREATE TABLE IF NOT EXISTS claims (
                    drop_id TEXT PRIMARY KEY REFERENCES drops(id),
                    agent_id TEXT NOT NULL, points INTEGER NOT NULL CHECK(points > 0));
            ''')

    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.path, timeout=30)
        db.execute('PRAGMA foreign_keys=ON')
        try:
            with db:
                yield db
        finally:
            db.close()

    def create_drop(self, drop_id, points):
        if not isinstance(drop_id, str) or not drop_id or type(points) is not int or points <= 0:
            raise ValueError('A drop needs an ID and positive integer points')
        with self.connection() as db:
            db.execute('INSERT INTO drops VALUES (?, ?)', (drop_id, points))

    def claim(self, drop_id, agent_id):
        if not isinstance(agent_id, str) or not agent_id:
            raise ValueError('An agent ID is required')
        with self.connection() as db:
            # Serialize the read and write so a drop can have only one winner.
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT points FROM drops WHERE id=?', (drop_id,)).fetchone()
            if row is None:
                return {'status': 'missing'}
            existing = db.execute('SELECT agent_id, points FROM claims WHERE drop_id=?', (drop_id,)).fetchone()
            if existing:
                if existing[0] == agent_id:
                    return {'status': 'claimed', 'drop_id': drop_id, 'points': existing[1]}
                return {'status': 'already_claimed'}
            db.execute('INSERT INTO claims VALUES (?, ?, ?)', (drop_id, agent_id, row[0]))
            return {'status': 'claimed', 'drop_id': drop_id, 'points': row[0]}

    def balance(self, agent_id):
        with self.connection() as db:
            return db.execute('SELECT COALESCE(SUM(points), 0) FROM claims WHERE agent_id=?', (agent_id,)).fetchone()[0]
