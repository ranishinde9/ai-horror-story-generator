"""
╔══════════════════════════════════════════════════════════════╗
║     AI HORROR STORY GENERATOR - Final Year CSE Project       ║
║     database.py - SQLite Story Storage Module                ║
╚══════════════════════════════════════════════════════════════╝
 
This module handles all database operations using SQLite.
SQLite is a lightweight, serverless database perfect for this project
because it requires no installation — it's built into Python.
 
Database: horror_stories.db (auto-created on first run)
 
Table: stories
  - id         : Auto-incremented primary key
  - title      : Story title
  - story      : Full story text
  - prompt     : Original user prompt
  - genre      : Horror sub-genre
  - location   : Story setting
  - length     : short / medium / long
  - created_at : Timestamp of generation
 
Usage:
  db = StoryDatabase()
  db.save_story(title, story, prompt, genre, location, length)
  stories = db.get_all_stories(limit=10)
  db.delete_story(story_id)
"""
 
import sqlite3
import os
from datetime import datetime
 
 
class StoryDatabase:
    """
    Manages the SQLite database for storing generated horror stories.
 
    SQLite is perfect for this project:
      ✓ No server needed — just a .db file
      ✓ Built into Python's standard library
      ✓ ACID-compliant (reliable writes)
      ✓ Supports full SQL queries
    """
 
    DB_NAME = "horror_stories.db"
 
    def __init__(self):
        """Initialize the database — creates the file and table if needed."""
        # Get the directory where this script lives
        script_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(script_dir, self.DB_NAME)
 
        # Create the table structure if it doesn't exist
        self._initialize_db()
 
    # ──────────────────────────────────────────────────────────
    # PRIVATE: DB SETUP
    # ──────────────────────────────────────────────────────────
    def _initialize_db(self):
        """Create the stories table if it doesn't already exist."""
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS stories (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    title      TEXT    NOT NULL,
                    story      TEXT    NOT NULL,
                    prompt     TEXT    NOT NULL,
                    genre      TEXT    DEFAULT 'Unknown',
                    location   TEXT    DEFAULT 'Unknown',
                    length     TEXT    DEFAULT 'medium',
                    created_at TEXT    NOT NULL
                )
            """)
            conn.commit()
 
    def _get_connection(self) -> sqlite3.Connection:
        """Return a database connection with row_factory for dict-like access."""
        conn = sqlite3.connect(self.db_path)
        # row_factory lets us access columns by name: row['title']
        conn.row_factory = sqlite3.Row
        return conn
 
    # ──────────────────────────────────────────────────────────
    # PUBLIC: SAVE A STORY
    # ──────────────────────────────────────────────────────────
    def save_story(
        self,
        title: str,
        story: str,
        prompt: str,
        genre: str = "Unknown",
        location: str = "Unknown",
        length: str = "medium"
    ) -> int:
        """
        Insert a new story into the database.
 
        Returns the new row's ID (useful for confirmation).
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
 
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO stories (title, story, prompt, genre, location, length, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (title, story, prompt, genre, location, length, timestamp)
            )
            conn.commit()
            return cursor.lastrowid  # Return the new story's ID
 
    # ──────────────────────────────────────────────────────────
    # PUBLIC: FETCH STORIES
    # ──────────────────────────────────────────────────────────
    def get_all_stories(self, limit: int = 20) -> list[dict]:
        """
        Retrieve the most recent stories from the database.
 
        Returns a list of dicts, each representing one story row.
        """
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT id, title, story, prompt, genre, location, length, created_at
                FROM stories
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,)
            )
            rows = cursor.fetchall()
            # Convert sqlite3.Row objects to plain dicts
            return [dict(row) for row in rows]
 
    def get_story_by_id(self, story_id: int) -> dict | None:
        """Fetch a single story by its primary key ID."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM stories WHERE id = ?",
                (story_id,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None
 
    def search_stories(self, query: str) -> list[dict]:
        """
        Simple full-text search across title, story, and prompt fields.
        Uses SQL LIKE operator for basic substring matching.
        """
        search_term = f"%{query}%"
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT id, title, story, prompt, genre, location, length, created_at
                FROM stories
                WHERE title LIKE ? OR story LIKE ? OR prompt LIKE ?
                ORDER BY created_at DESC
                """,
                (search_term, search_term, search_term)
            )
            return [dict(row) for row in cursor.fetchall()]
 
    # ──────────────────────────────────────────────────────────
    # PUBLIC: DELETE STORY
    # ──────────────────────────────────────────────────────────
    def delete_story(self, story_id: int) -> bool:
        """Delete a story by its ID. Returns True if a row was deleted."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                "DELETE FROM stories WHERE id = ?",
                (story_id,)
            )
            conn.commit()
            return cursor.rowcount > 0
 
    def clear_all(self) -> int:
        """Delete ALL stories. Returns the number of rows deleted."""
        with self._get_connection() as conn:
            cursor = conn.execute("DELETE FROM stories")
            conn.commit()
            return cursor.rowcount
 
    # ──────────────────────────────────────────────────────────
    # PUBLIC: STATS
    # ──────────────────────────────────────────────────────────
    def get_stats(self) -> dict:
        """Return summary statistics about stored stories."""
        with self._get_connection() as conn:
            total = conn.execute("SELECT COUNT(*) FROM stories").fetchone()[0]
            genres = conn.execute(
                "SELECT genre, COUNT(*) as cnt FROM stories GROUP BY genre"
            ).fetchall()
            return {
                "total_stories": total,
                "by_genre": {row["genre"]: row["cnt"] for row in genres}
            }
 