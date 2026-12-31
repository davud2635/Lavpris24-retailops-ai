import sqlite3
from pathlib import Path

DB_PATH = Path("retail_erp.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            sku TEXT PRIMARY KEY,
            product_name TEXT,
            chain TEXT,
            stock_units INTEGER,
            weekly_sales INTEGER,
            waste_pct REAL,
            supplier TEXT
        )
    """)
    sample_data = [
        ("SKU-101", "Økologisk Sødmælk 1L", "Nordic Fresh", 420, 600, 4.2, "Arla"),
        ("SKU-102", "Kyllingebryst 450g", "Lavpris24", 150, 310, 8.5, "Danpo"),
        ("SKU-103", "Rugbrød Fuldkorn", "Lavpris24", 800, 750, 2.1, "Schulstad"),
        ("SKU-104", "Sæsonens Grøntkasse", "GrøntDirekte", 95, 220, 6.8, "Egen Drift"),
        ("SKU-105", "Kaffe Hele Bønner 1kg", "ProFood Engros", 540, 180, 0.3, "BKI"),
    ]
    cur.executemany("INSERT OR REPLACE INTO inventory VALUES (?, ?, ?, ?, ?, ?, ?)", sample_data)
    conn.commit()
    conn.close()

def query_inventory(chain: str | None = None, min_waste_pct: float = 0.0) -> list[dict]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    query = "SELECT * FROM inventory WHERE waste_pct >= ?"
    params: list = [min_waste_pct]
    if chain:
        query += " AND LOWER(chain) LIKE LOWER(?)"
        params.append(f"%{chain}%")
    rows = cur.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]