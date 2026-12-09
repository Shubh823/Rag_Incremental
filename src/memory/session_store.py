
import sqlite3
from pathlib import Path

PROJECT_FOLDER = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_FOLDER / "storage" / "memory.db"


def get_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DATABASE_PATH)


def create_tables():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def save_message(session_id, role, content):
    create_tables()
    connection = get_connection()

    connection.execute(
        """
        INSERT INTO conversations (session_id, role, content)
        VALUES (?, ?, ?)
        """,
        (session_id, role, content)
    )

    connection.commit()
    connection.close()


def get_session(session_id):
    create_tables()
    connection = get_connection()

    messages = connection.execute(
        """
        SELECT role, content
        FROM conversations
        WHERE session_id = ?
        ORDER BY id
        """,
        (session_id,)
    ).fetchall()

    connection.close()

    return [
        {"role": role, "content": content}
        for role, content in messages
    ]


def delete_session(session_id):
    create_tables()
    connection = get_connection()

    connection.execute(
        "DELETE FROM conversations WHERE session_id = ?",
        (session_id,)
    )

    connection.commit()
    connection.close()
