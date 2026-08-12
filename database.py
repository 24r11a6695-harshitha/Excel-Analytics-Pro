import sqlite3
import hashlib

DB_NAME = "analytics.db"

def get_db():
    """Connects to the SQLite database and returns rows as dictionaries."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database schema for users and upload history."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Create Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    ''')
    
    # Create Excel History Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS excel_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            filename TEXT NOT NULL,
            row_count INTEGER NOT NULL,
            col_count INTEGER NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            action_type TEXT DEFAULT 'UPLOADED',
            notes TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

def hash_password(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def register_user(username, password):
    conn = get_db()
    cursor = conn.cursor()
    hashed_pwd = hash_password(password)
    try:
        cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, hashed_pwd))
        conn.commit()
        return True, "Registration successful!"
    except sqlite3.IntegrityError:
        return False, "Username already exists."
    finally:
        conn.close()

def verify_user(username, password):
    conn = get_db()
    cursor = conn.cursor()
    hashed_pwd = hash_password(password)
    cursor.execute("SELECT * FROM users WHERE username = ? AND password_hash = ?", (username, hashed_pwd))
    user = cursor.fetchone()
    conn.close()
    return user is not None

def save_excel_history(username, filename, row_count, col_count, action_type="UPLOADED", notes=""):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO excel_history (username, filename, row_count, col_count, action_type, notes) VALUES (?, ?, ?, ?, ?, ?)",
        (username, filename, row_count, col_count, action_type, notes)
    )
    conn.commit()
    conn.close()

# --- ADDED: Fetch upload history from database ---
def get_user_history(username):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT filename, row_count, col_count, timestamp, action_type 
        FROM excel_history 
        WHERE username = ? 
        ORDER BY timestamp DESC
    """, (username,))
    history = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return history