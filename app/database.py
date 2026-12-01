import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "aira_history.db"


def get_connection():
    """Create a database connection."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    """Create chat, message, memory and summary tables."""

    with get_connection() as connection:

        # Conversations
        connection.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Messages
        connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (chat_id)
                    REFERENCES chats(id)
                    ON DELETE CASCADE
            )
        """)

        # Personal long-term memories
        connection.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                memory_key TEXT NOT NULL UNIQUE,
                memory_value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Conversation summaries
        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversation_summaries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL UNIQUE,
                summary TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (chat_id)
                    REFERENCES chats(id)
                    ON DELETE CASCADE
            )
        """)

        # Indexes
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_chat_id
            ON messages(chat_id)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_chats_updated_at
            ON chats(updated_at)
        """)


# ---------------- CHAT FUNCTIONS ----------------

def create_chat(title="New Conversation"):
    """Create a new conversation."""

    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO chats (title) VALUES (?)",
            (title,)
        )

        return cursor.lastrowid


def save_message(chat_id, role, content):
    """Save a message and update conversation timestamp."""

    with get_connection() as connection:

        connection.execute(
            """
            INSERT INTO messages (chat_id, role, content)
            VALUES (?, ?, ?)
            """,
            (chat_id, role, content)
        )

        connection.execute(
            """
            UPDATE chats
            SET updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (chat_id,)
        )


def get_all_chats():
    """Retrieve all conversations."""

    with get_connection() as connection:
        chats = connection.execute(
            """
            SELECT * FROM chats
            ORDER BY updated_at DESC
            """
        ).fetchall()

        return [dict(chat) for chat in chats]


def get_chat_messages(chat_id):
    """Retrieve messages from a conversation."""

    with get_connection() as connection:
        messages = connection.execute(
            """
            SELECT role, content, created_at
            FROM messages
            WHERE chat_id = ?
            ORDER BY id ASC
            """,
            (chat_id,)
        ).fetchall()

        return [dict(message) for message in messages]


def update_chat_title(chat_id, title):
    """Update conversation title."""

    with get_connection() as connection:
        connection.execute(
            """
            UPDATE chats
            SET title = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (title, chat_id)
        )


def delete_chat(chat_id):
    """Delete a conversation and its messages."""

    with get_connection() as connection:
        connection.execute(
            "DELETE FROM chats WHERE id = ?",
            (chat_id,)
        )


def clear_all_chats():
    """Delete all conversations but preserve personal memories."""

    with get_connection() as connection:
        connection.execute("DELETE FROM chats")


# ---------------- LONG-TERM MEMORY FUNCTIONS ----------------

def save_memory(memory_key, memory_value):
    """Save or update a personal memory."""

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO memories (memory_key, memory_value)
            VALUES (?, ?)
            ON CONFLICT(memory_key)
            DO UPDATE SET
                memory_value = excluded.memory_value,
                updated_at = CURRENT_TIMESTAMP
            """,
            (memory_key, memory_value)
        )


def get_all_memories():
    """Retrieve all saved personal memories."""

    with get_connection() as connection:
        memories = connection.execute(
            """
            SELECT memory_key, memory_value
            FROM memories
            ORDER BY updated_at DESC
            """
        ).fetchall()

        return [dict(memory) for memory in memories]


def search_memories(keyword):
    """Search personal memories using a keyword."""

    with get_connection() as connection:
        memories = connection.execute(
            """
            SELECT memory_key, memory_value
            FROM memories
            WHERE memory_key LIKE ?
               OR memory_value LIKE ?
            ORDER BY updated_at DESC
            """,
            (f"%{keyword}%", f"%{keyword}%")
        ).fetchall()

        return [dict(memory) for memory in memories]


def delete_memory(memory_key):
    """Delete a specific personal memory."""

    with get_connection() as connection:
        connection.execute(
            "DELETE FROM memories WHERE memory_key = ?",
            (memory_key,)
        )


def clear_all_memories():
    """Delete all personal memories."""

    with get_connection() as connection:
        connection.execute("DELETE FROM memories")


# ---------------- CONVERSATION SUMMARY FUNCTIONS ----------------

def save_conversation_summary(chat_id, summary):
    """Save or update a conversation summary."""

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO conversation_summaries (chat_id, summary)
            VALUES (?, ?)
            ON CONFLICT(chat_id)
            DO UPDATE SET
                summary = excluded.summary,
                updated_at = CURRENT_TIMESTAMP
            """,
            (chat_id, summary)
        )


def get_conversation_summary(chat_id):
    """Retrieve a conversation summary."""

    with get_connection() as connection:
        summary = connection.execute(
            """
            SELECT summary
            FROM conversation_summaries
            WHERE chat_id = ?
            """,
            (chat_id,)
        ).fetchone()

        return summary["summary"] if summary else None


def get_all_conversation_summaries():
    """Retrieve summaries from all conversations."""

    with get_connection() as connection:
        summaries = connection.execute(
            """
            SELECT c.title, s.summary, s.updated_at
            FROM conversation_summaries s
            JOIN chats c ON c.id = s.chat_id
            ORDER BY s.updated_at DESC
            """
        ).fetchall()

        return [dict(summary) for summary in summaries]