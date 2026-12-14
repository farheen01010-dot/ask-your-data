import os
import sqlite3
import pandas as pd

os.makedirs("powerbi_data", exist_ok=True)
conn = sqlite3.connect("sales.db")

for table in ["customers", "products", "orders", "order_items"]:
    df = pd.read_sql_query(f"SELECT * FROM {table}", conn)
    df.to_csv(f"powerbi_data/{table}.csv", index=False)
    print(f"{table}: {len(df)} rows exported")

conn.close()
