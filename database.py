import sqlite3
from pathlib import Path

DB = Path(__file__).with_name("life_os.db")


def connect():
    return sqlite3.connect(DB)


def init_db():
    with connect() as connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                category TEXT,
                deadline TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )"""
        )
        connection.execute(
            """CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                goal_id INTEGER,
                title TEXT NOT NULL,
                done INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(goal_id) REFERENCES goals(id)
            )"""
        )
        connection.execute(
            """CREATE TABLE IF NOT EXISTS reflections (
                id INTEGER PRIMARY KEY,
                wins TEXT,
                improve TEXT,
                next_week TEXT,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )"""
        )


def add_goal(title, category, deadline):
    with connect() as connection:
        cursor = connection.execute(
            "INSERT INTO goals(title, category, deadline) VALUES (?, ?, ?)",
            (title, category, deadline),
        )
        return cursor.lastrowid


def get_goals():
    with connect() as connection:
        return connection.execute(
            "SELECT id, title, category, deadline, created_at FROM goals ORDER BY id DESC"
        ).fetchall()


def add_task(goal_id, title):
    with connect() as connection:
        connection.execute(
            "INSERT INTO tasks(goal_id, title) VALUES (?, ?)", (goal_id, title)
        )


def get_tasks():
    with connect() as connection:
        return connection.execute(
            "SELECT id, title, goal_id, done, created_at FROM tasks ORDER BY done, id DESC"
        ).fetchall()


def complete_task(task_id, done=True):
    with connect() as connection:
        connection.execute(
            "UPDATE tasks SET done = ? WHERE id = ?", (int(done), task_id)
        )


def weekly_stats():
    with connect() as connection:
        return connection.execute(
            """SELECT COUNT(*), COALESCE(SUM(done), 0)
               FROM tasks
               WHERE created_at >= datetime('now', '-7 days')"""
        ).fetchone()


def save_reflection(wins, improve, next_week):
    with connect() as connection:
        connection.execute(
            "INSERT INTO reflections(wins, improve, next_week) VALUES (?, ?, ?)",
            (wins, improve, next_week),
        )


def get_reflection():
    with connect() as connection:
        return connection.execute(
            "SELECT wins, improve, next_week FROM reflections ORDER BY id DESC LIMIT 1"
        ).fetchone()
