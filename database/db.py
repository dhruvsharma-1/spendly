import sqlite3
import os
from werkzeug.security import generate_password_hash
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'spendly.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now'))
        )
    ''')
    
    # Create expenses table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            description TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def seed_db():
    conn = get_db()
    cursor = conn.cursor()
    
    # Check if data already exists
    cursor.execute('SELECT COUNT(*) FROM users')
    if cursor.fetchone()[0] > 0:
        conn.close()
        return

    # Insert demo user
    demo_password_hash = generate_password_hash('demo123')
    cursor.execute('''
        INSERT INTO users (name, email, password_hash)
        VALUES (?, ?, ?)
    ''', ('Demo User', 'demo@spendly.com', demo_password_hash))
    
    user_id = cursor.lastrowid
    
    # Categories: Food, Transport, Bills, Health, Entertainment, Shopping, Other
    current_month = datetime.now().strftime('%Y-%m-')
    expenses = [
        (user_id, 45.50, 'Food', current_month + '01', 'Weekly groceries'),
        (user_id, 12.00, 'Transport', current_month + '02', 'Bus pass'),
        (user_id, 120.00, 'Bills', current_month + '03', 'Electricity bill'),
        (user_id, 30.00, 'Health', current_month + '05', 'Pharmacy'),
        (user_id, 60.00, 'Entertainment', current_month + '07', 'Movie night'),
        (user_id, 85.25, 'Shopping', current_month + '10', 'New shoes'),
        (user_id, 15.00, 'Other', current_month + '12', 'Gift for friend'),
        (user_id, 22.40, 'Food', current_month + '15', 'Lunch with colleagues')
    ]
    
    cursor.executemany('''
        INSERT INTO expenses (user_id, amount, category, date, description)
        VALUES (?, ?, ?, ?, ?)
    ''', expenses)
    
    conn.commit()
    conn.close()
