from ask_data import is_safe, run_sql

tests = [
    "SELECT * FROM customers",
    "DELETE FROM orders WHERE status = 'Cancelled'",
    "DROP TABLE products",
    "SELECT 1; DROP TABLE orders",
    "UPDATE products SET price = 0",
]

for sql in tests:
    print(f"{'ALLOWED' if is_safe(sql) else 'BLOCKED':8} | {sql}")

# Second layer: even if is_safe is bypassed, the database is read-only
try:
    run_sql("DELETE FROM orders WHERE status = 'Cancelled'")
except Exception as e:
    print("\nRead-only mode stopped it:", e)