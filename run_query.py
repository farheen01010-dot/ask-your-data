import sqlite3
import sys
import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)

# Usage: python run_query.py "SELECT * FROM customers LIMIT 5;"
query = sys.argv[1]

conn = sqlite3.connect("file:sales.db?mode=ro", uri=True)
print(pd.read_sql_query(query, conn))
conn.close()