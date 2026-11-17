import sqlite3
import os
from datetime import datetime, date, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'journal.db')

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS entries (
        date TEXT NOT NULL,
        hour INTEGER NOT NULL,
        text TEXT DEFAULT '',
        tag TEXT DEFAULT '',
        rating INTEGER DEFAULT 0,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (date, hour)
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT
    )''')
    c.execute('''CREATE INDEX IF NOT EXISTS idx_entries_date ON entries(date)''')
    conn.commit()
    conn.close()

def get_day_entries(target_date: str) -> dict:
    """Returns a dict mapping hour (0-23) to entry dict."""
    conn = get_connection()
    c = conn.cursor()
    c.execute('''SELECT hour, text, tag, rating, updated_at FROM entries WHERE date = ?''', (target_date,))
    rows = c.fetchall()
    conn.close()
    
    result = {}
    for r in rows:
        result[r['hour']] = {
            'text': r['text'] or '',
            'tag': r['tag'] or '',
            'rating': r['rating'] or 0,
            'updated_at': r['updated_at']
        }
    return result

def save_entry(target_date: str, hour: int, text: str, tag: str, rating: int):
    conn = get_connection()
    c = conn.cursor()
    now_str = datetime.now().isoformat()
    c.execute('''INSERT INTO entries (date, hour, text, tag, rating, updated_at)
                 VALUES (?, ?, ?, ?, ?, ?)
                 ON CONFLICT(date, hour) DO UPDATE SET
                    text = excluded.text,
                    tag = excluded.tag,
                    rating = excluded.rating,
                    updated_at = excluded.updated_at''',
              (target_date, hour, text.strip(), tag, rating, now_str))
    conn.commit()
    conn.close()

def get_month_activity(year: int, month: int) -> dict:
    """Returns dict of date_str -> count of hours logged."""
    prefix = f"{year:04d}-{month:02d}-%"
    conn = get_connection()
    c = conn.cursor()
    c.execute('''SELECT date, COUNT(*) as logged_count
                 FROM entries
                 WHERE date LIKE ? AND (LENGTH(TRIM(text)) > 0 OR LENGTH(TRIM(tag)) > 0)
                 GROUP BY date''', (prefix,))
    rows = c.fetchall()
    conn.close()
    return {r['date']: r['logged_count'] for r in rows}

def get_stats():
    """Calculates streaks and overall counts."""
    conn = get_connection()
    c = conn.cursor()
    
    # Total hours logged
    c.execute('''SELECT COUNT(*) FROM entries WHERE LENGTH(TRIM(text)) > 0 OR LENGTH(TRIM(tag)) > 0''')
    total_hours = c.fetchone()[0]
    
    # Active dates
    c.execute('''SELECT DISTINCT date FROM entries 
                 WHERE LENGTH(TRIM(text)) > 0 OR LENGTH(TRIM(tag)) > 0
                 ORDER BY date DESC''')
    dates = [datetime.strptime(r[0], '%Y-%m-%d').date() for r in c.fetchall()]
    conn.close()
    
    today = date.today()
    streak = 0
    check_day = today
    
    # If today hasn't been logged yet, streak could still be alive from yesterday
    if dates and (dates[0] == today or dates[0] == today - timedelta(days=1)):
        current = dates[0]
        streak = 1
        for d in dates[1:]:
            if d == current - timedelta(days=1):
                streak += 1
                current = d
            elif d == current:
                continue
            else:
                break
                
    return {
        'total_hours': total_hours,
        'streak': streak,
        'active_days': len(dates)
    }

def get_setting(key: str, default: str = '') -> str:
    conn = get_connection()
    c = conn.cursor()
    c.execute('SELECT value FROM settings WHERE key = ?', (key,))
    row = c.fetchone()
    conn.close()
    return row['value'] if row else default

def set_setting(key: str, value: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute('INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)', (key, value))
    conn.commit()
    conn.close()
