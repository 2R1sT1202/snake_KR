"""Хранение завершённых партий в SQLite."""
import sqlite3
from datetime import datetime
from pathlib import Path

class Repository:
    def __init__(self, path):
        self.path = Path(path)
        with sqlite3.connect(self.path) as con:
            con.execute('''CREATE TABLE IF NOT EXISTS games (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                score INTEGER NOT NULL CHECK(score >= 0),
                duration INTEGER NOT NULL CHECK(duration >= 0),
                speed TEXT NOT NULL, result TEXT NOT NULL, finished_at TEXT NOT NULL)''')

    def save(self, score, duration, speed, result):
        with sqlite3.connect(self.path) as con:
            con.execute('INSERT INTO games(score,duration,speed,result,finished_at) VALUES(?,?,?,?,?)',
                        (score, duration, speed, result, datetime.now().isoformat(timespec='seconds')))

    def history(self):
        with sqlite3.connect(self.path) as con:
            return con.execute('SELECT score,duration,speed,result,finished_at FROM games ORDER BY id DESC LIMIT 50').fetchall()

    def best(self):
        with sqlite3.connect(self.path) as con:
            return con.execute('SELECT COALESCE(MAX(score),0) FROM games').fetchone()[0]
