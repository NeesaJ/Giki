import sqlite3
from contextlib import contextmanager
from typing import List, Dict
import os
import re

DB_PATH = os.path.join(os.path.dirname(__file__), 'minecraft_articles.db')

def sanitize_utf8(text: str) -> str:
    """Remove invalid UTF-8 characters and surrogate pairs - ULTRA AGGRESSIVE VERSION."""
    if not text:
        return ""
    try:
        # Convert to string if not already
        if not isinstance(text, str):
            text = str(text)
        
        # METHOD 1: Remove ALL surrogates first (most important!)
        text = ''.join(char for char in text if not (0xD800 <= ord(char) <= 0xDFFF))
        
        # METHOD 2: Encode to bytes with error handling, decode back
        # This removes any characters that can't be encoded
        text = text.encode('utf-8', errors='ignore').decode('utf-8', errors='ignore')
        
        # METHOD 3: Remove surrogates AGAIN (in case encoding introduced any)
        text = ''.join(char for char in text if not (0xD800 <= ord(char) <= 0xDFFF))
        
        # METHOD 4: Remove control characters
        text = re.sub(r'[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F-\x9F]', '', text)
        
        # METHOD 5: Final validation - only keep characters that can be encoded
        result = []
        for char in text:
            try:
                char.encode('utf-8')
                # Also check it's not a surrogate
                if not (0xD800 <= ord(char) <= 0xDFFF):
                    result.append(char)
            except:
                pass  # Skip characters that can't be encoded
        text = ''.join(result)
        
        return text
    except Exception as e:
        print(f"Warning: UTF-8 sanitization error: {e}")
        # ULTIMATE FALLBACK: Only ASCII + basic Latin
        return ''.join(char for char in text if ord(char) < 128)

@contextmanager
def get_conn():
    # Use a custom text factory that handles encoding safely
    def safe_text_factory(data):
        if isinstance(data, bytes):
            try:
                return data.decode('utf-8', errors='replace')
            except:
                return data.decode('utf-8', errors='ignore')
        return str(data)
    
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.text_factory = safe_text_factory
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
    saved_count = 0
    with get_conn() as conn:
        for idx, article in enumerate(articles):
            try:
                print(f"\n[DEBUG] Processing article {idx + 1}/{len(articles)}: {article.get('title', 'Unknown')[:50]}")
                
                # Step 1: Get raw values
                try:
                    raw_title = article.get('title', '')
                    raw_content = article.get('content', '')
                    raw_url = article.get('url', '')
                    raw_category = article.get('category', '')
                    print(f"[DEBUG] Step 1: Got raw values")
                except Exception as e:
                    print(f"[ERROR] Step 1 failed: {e}")
                    continue
                
                # Step 2: Convert to string
                try:
                    title_str = str(raw_title) if raw_title else ''
                    content_str = str(raw_content) if raw_content else ''
                    url_str = str(raw_url) if raw_url else ''
                    category_str = str(raw_category) if raw_category else None
                    print(f"[DEBUG] Step 2: Converted to strings")
                except Exception as e:
                    print(f"[ERROR] Step 2 failed: {e}")
                    continue
                
                # Step 3: Sanitize
                try:
                    title = sanitize_utf8(title_str) if title_str else ''
                    content = sanitize_utf8(content_str) if content_str else ''
                    category = sanitize_utf8(category_str) if category_str else None
                    print(f"[DEBUG] Step 3: Sanitized UTF-8")
                except Exception as e:
                    print(f"[ERROR] Step 3 (sanitize) failed: {e}")
                    import traceback
                    traceback.print_exc()
                    continue
                
                # Step 4: Remove surrogates again
                try:
                    title = ''.join(c for c in title if not (0xD800 <= ord(c) <= 0xDFFF))
                    content = ''.join(c for c in content if not (0xD800 <= ord(c) <= 0xDFFF))
                    if category:
                        category = ''.join(c for c in category if not (0xD800 <= ord(c) <= 0xDFFF))
                    if not category:
                        category = None
                    print(f"[DEBUG] Step 4: Removed surrogates")
                except Exception as e:
                    print(f"[ERROR] Step 4 (remove surrogates) failed: {e}")
                    import traceback
                    traceback.print_exc()
                    continue
                
                # Step 5: Final encode/decode test
                try:
                    title.encode('utf-8')
                    content.encode('utf-8')
                    if category:
                        category.encode('utf-8')
                    print(f"[DEBUG] Step 5: UTF-8 encoding test passed")
                except UnicodeEncodeError as e:
                    print(f"[ERROR] Step 5 (encode test) failed: {e}")
                    print(f"[ERROR] Problematic text preview: title={title[:50]}, content={content[:50]}")
                    # Try one more aggressive clean
                    title = title.encode('utf-8', errors='ignore').decode('utf-8', errors='ignore')
                    content = content.encode('utf-8', errors='ignore').decode('utf-8', errors='ignore')
                    if category:
                        category = category.encode('utf-8', errors='ignore').decode('utf-8', errors='ignore')
                
                # Step 6: ULTRA AGGRESSIVE final cleaning
                try:
                    # One more pass of sanitization
                    title = sanitize_utf8(title)
                    content = sanitize_utf8(content)
                    if category:
                        category = sanitize_utf8(category)
                    
                    # Verify each can be encoded
                    title.encode('utf-8')
                    content.encode('utf-8')
                    if category:
                        category.encode('utf-8')
                    
                    print(f"[DEBUG] Step 6: Final UTF-8 validation passed")
                except Exception as e:
                    print(f"[WARNING] Step 6 (final encoding) had issues: {e}")
                    # Last resort: ASCII only
                    title = title.encode('ascii', errors='ignore').decode('ascii')
                    content = content.encode('ascii', errors='ignore').decode('ascii')
                    if category:
                        category = category.encode('ascii', errors='ignore').decode('ascii')
                
                # Step 7: Insert into database with error handling
                try:
                    # Use parameterized query with explicit encoding
                    conn.execute(
                        """INSERT OR IGNORE INTO articles (title, content, url, category) VALUES (?, ?, ?, ?)""",
                        (
                            title if title else '',
                            content if content else '',
                            url_str if url_str else '',
                            category if category else None
                        )
                    )
                    print(f"[DEBUG] Step 7: Inserted into database successfully")
                    saved_count += 1
                except Exception as e:
                    error_msg = str(e)
                    print(f"[ERROR] Step 7 (database insert) failed: {error_msg}")
                    
                    # If it's a UTF-8 error, try one more aggressive clean
                    if 'utf-8' in error_msg.lower() or 'surrogate' in error_msg.lower():
                        print(f"[DEBUG] Attempting emergency ASCII-only save...")
                        try:
                            title_ascii = title.encode('ascii', errors='ignore').decode('ascii')[:500]
                            content_ascii = content.encode('ascii', errors='ignore').decode('ascii')[:10000]  # Limit size
                            category_ascii = category.encode('ascii', errors='ignore').decode('ascii') if category else None
                            
                            conn.execute(
                                """INSERT OR IGNORE INTO articles (title, content, url, category) VALUES (?, ?, ?, ?)""",
                                (title_ascii, content_ascii, url_str, category_ascii)
                            )
                            print(f"[DEBUG] Emergency ASCII save succeeded")
                            saved_count += 1
                        except Exception as e2:
                            print(f"[ERROR] Emergency save also failed: {e2}")
                            import traceback
                            traceback.print_exc()
                    else:
                        import traceback
                        traceback.print_exc()
                    continue
                    
            except Exception as e:
                print(f"[ERROR] Unexpected error processing article {idx + 1}: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        try:
            conn.commit()
            print(f"[DEBUG] Committed transaction")
        except Exception as e:
            print(f"[ERROR] Commit failed: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n✅ Successfully saved {saved_count} out of {len(articles)} articles to database.")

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
