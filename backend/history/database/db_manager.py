import os
import sqlite3
import pandas as pd
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DB_PATH = os.path.join(BASE_DIR, 'deepshield.db')

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    """
    Initializes the SQLite database structure.
    Wipes and recreates the table if it is in an older, incompatible format.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # Check if table exists and matches new schema (by verifying case_id column presence)
    try:
        cursor.execute("SELECT case_id FROM history LIMIT 1")
    except sqlite3.OperationalError:
        print("Database schema outdated. Dropping legacy history table...")
        cursor.execute("DROP TABLE IF EXISTS history")
        
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            case_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            app_name TEXT NOT NULL,
            window_title TEXT NOT NULL,
            verdict TEXT NOT NULL,
            confidence REAL NOT NULL,
            trust_score INTEGER NOT NULL,
            checks_json TEXT NOT NULL,
            screenshot_path TEXT,
            processing_time REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def generate_next_case_id():
    """
    Generates the next Case ID string (e.g. CASE-0024).
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id FROM history ORDER BY id DESC LIMIT 1")
        row = cursor.fetchone()
        next_val = 1 if row is None else row[0] + 1
    except Exception:
        next_val = 1
    conn.close()
    return f"CASE-{next_val:04d}"

def log_prediction(case_id, app_name, window_title, verdict, confidence, trust_score, checks_json, screenshot_path, processing_time):
    """
    Logs an individual prediction result into the SQLite database.
    """
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO history (case_id, timestamp, app_name, window_title, verdict, confidence, trust_score, checks_json, screenshot_path, processing_time)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (case_id, timestamp, app_name, window_title, verdict, confidence, trust_score, checks_json, screenshot_path, processing_time))
    conn.commit()
    conn.close()

def get_history_dataframe():
    """
    Queries history and returns a pandas DataFrame.
    """
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM history ORDER BY id DESC", conn)
    conn.close()
    return df

def clear_db_history():
    """
    Deletes all records from the history table.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM history")
    conn.commit()
    conn.close()

def get_dashboard_statistics():
    """
    Fetches aggregate statistics for dashboard panels.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # 1. Total Scanned
        cursor.execute("SELECT COUNT(*) FROM history")
        total_scanned = cursor.fetchone()[0]
        
        # 2. Total Real
        cursor.execute("SELECT COUNT(*) FROM history WHERE verdict = 'Real'")
        total_real = cursor.fetchone()[0]
        
        # 3. Total Fake
        cursor.execute("SELECT COUNT(*) FROM history WHERE verdict = 'Fake'")
        total_fake = cursor.fetchone()[0]
        
        # 4. App counts
        cursor.execute("SELECT app_name, COUNT(*) as count FROM history GROUP BY app_name ORDER BY count DESC LIMIT 5")
        top_apps = cursor.fetchall()
    except sqlite3.OperationalError:
        # Fallback if DB not fully loaded
        total_scanned, total_real, total_fake, top_apps = 0, 0, 0, []
        
    conn.close()
    
    return {
        'total_scanned': total_scanned,
        'total_real': total_real,
        'total_fake': total_fake,
        'top_apps': top_apps
    }
