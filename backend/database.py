import sqlite3
from datetime import datetime
from pathlib import Path

def create_database():
    DB_PATH = Path(__file__).resolve().parent.parent / "data" / "aksjer.db"

    dbConnect = sqlite3.connect("aksjer.db")
    cursor = dbConnect.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS aksjer (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ticker TEXT,
        pris REAL,
        dato TEXT
    )
    """)

    dbConnect.commit()
    dbConnect.close()

def save_values(ticker, pris):
    dbConnect = sqlite3.connect("aksjer.db")
    cursor = dbConnect.cursor()

    dato = datetime.now().strftime("%Y-%m-%d")

    cursor.execute("""
    INSERT INTO aksjer (ticker, pris, dato)
    VALUES (?, ?, ?)
    """, (ticker, pris, dato))

    dbConnect.commit()
    dbConnect.close()

def get_stocks(ticker):
    dbConnect = sqlite3.connect("aksjer.db")
    cursor = dbConnect.cursor()

    cursor.execute("""
    SELECT pris FROM aksjer
    WHERE ticker = ?
    ORDER BY id DESC
    LIMIT 1
    """, (ticker,)) #sort by highest id, fetches the newest value

    result = cursor.fetchone()

    dbConnect.close()

    return result[0] if result else None #return None if no result exist