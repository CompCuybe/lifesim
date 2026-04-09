import sqlite3
from .state import GlobalState

class Logger:
    def __init__(self, db_path: str):
        self.conn = sqlite3.connect(db_path)
        self.create_tables()

    def create_tables(self):
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY,
                run_id TEXT,
                day INTEGER,
                phase TEXT,
                event TEXT
            )
        ''')
        self.conn.commit()

    def log_event(self, state: GlobalState, event: str):
        self.conn.execute(
            'INSERT INTO events (run_id, day, phase, event) VALUES (?, ?, ?, ?)',
            (state.run_id, state.day, state.phase.value, event)
        )
        self.conn.commit()

    def close(self):
        self.conn.close()