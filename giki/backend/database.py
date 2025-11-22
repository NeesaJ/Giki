import sqlite3
from contextlib import contextmanager
from typing import List, Dict
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'minecraft_articles.db')

@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    """Create articles table if it doesn't exist."""
    with get_conn() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            url TEXT UNIQUE NOT NULL,
            category TEXT,
            scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)
        conn.commit()

def save_articles(articles: List[Dict]):
    """Bulk insert article dicts into the database."""
    with get_conn() as conn:
        for article in articles:
            try:
                conn.execute(
                    """INSERT OR IGNORE INTO articles (title, content, url, category) VALUES (?, ?, ?, ?)""",
                    (article['title'], article['content'], article['url'], article.get('category'))
                )
            except Exception as e:
                print(f"Error saving article {article['title']} ({article['url']}): {e}")
        conn.commit()

def get_all_articles() -> List[Dict]:
    """Retrieve all articles as list of dicts from database."""
    with get_conn() as conn:
        cursor = conn.execute("SELECT title, content, url, category FROM articles")
        return [
            {
                "title": row[0],
                "content": row[1],
                "url": row[2],
                "category": row[3]
            } for row in cursor.fetchall()
        ]

def is_cache_populated() -> bool:
    """Return True if database contains at least one article."""
    with get_conn() as conn:
        cursor = conn.execute("SELECT COUNT(*) FROM articles")
        return cursor.fetchone()[0] > 0

def get_article_count() -> int:
    """Return count of articles in database."""
    with get_conn() as conn:
        cursor = conn.execute("SELECT COUNT(*) FROM articles")
        return cursor.fetchone()[0]

def clear_cache():
    """Delete all rows from articles (does NOT drop table)."""
    with get_conn() as conn:
        conn.execute("DELETE FROM articles")
        conn.commit()
