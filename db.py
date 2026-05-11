import sqlite3
from datetime import datetime

conn = sqlite3.connect("db.sqlite3")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    user_id INTEGER UNIQUE
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS news (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    media_type TEXT,
    file_id TEXT,
    caption TEXT,
    text_content TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
conn.commit()

def add_user(user_id: int):
    cursor.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user_id,))
    conn.commit()

def get_all_users():
    cursor.execute("SELECT user_id FROM users")
    return [row[0] for row in cursor.fetchall()]

def add_news(media_type: str, file_id: str, caption: str, text_content: str):
    cursor.execute(
        "INSERT INTO news (media_type, file_id, caption, text_content) VALUES (?, ?, ?, ?)",
        (media_type, file_id, caption, text_content)
    )
    conn.commit()

def get_all_news():
    cursor.execute("SELECT id, media_type, caption, text_content, created_at FROM news ORDER BY id DESC")
    return cursor.fetchall()

def delete_news(news_id: int):
    cursor.execute("DELETE FROM news WHERE id = ?", (news_id,))
    conn.commit()
    return cursor.rowcount > 0