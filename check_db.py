import sqlite3

conn = sqlite3.connect("sales.db")
for table in ["customers", "products", "orders", "order_items"]:
    count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(table, count)