import sqlite3
import random
from datetime import date, timedelta

random.seed(42)

conn = sqlite3.connect("sales.db")
cur = conn.cursor()

# 1. Create the tables
cur.executescript("""
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name        TEXT,
    city        TEXT,
    region      TEXT,
    signup_date TEXT
);

CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    name       TEXT,
    category   TEXT,
    price      REAL
);

CREATE TABLE orders (
    order_id    INTEGER PRIMARY KEY,
    customer_id INTEGER,
    order_date  TEXT,
    status      TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE order_items (
    item_id    INTEGER PRIMARY KEY,
    order_id   INTEGER,
    product_id INTEGER,
    quantity   INTEGER,
    unit_price REAL,
    FOREIGN KEY (order_id)   REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);
""")

# 2. Customers
cities = {
    "Delhi": "North", "Gurugram": "North", "Lucknow": "North",
    "Mumbai": "West", "Pune": "West", "Ahmedabad": "West",
    "Bengaluru": "South", "Chennai": "South", "Hyderabad": "South",
    "Kolkata": "East", "Patna": "East", "Bhubaneswar": "East",
}
first = ["Aarav", "Sara", "Rohan", "Ananya", "Imran", "Priya", "Kabir", "Meera",
         "Vikram", "Zoya", "Arjun", "Neha", "Rahul", "Fatima", "Karan", "Isha"]
last = ["Sharma", "Khan", "Verma", "Gupta", "Singh", "Ali", "Patel", "Reddy",
        "Das", "Nair", "Mehta", "Joshi"]

customers = []
for cid in range(1, 201):
    city = random.choice(list(cities))
    signup = date(2024, 1, 1) + timedelta(days=random.randint(0, 700))
    customers.append((cid, f"{random.choice(first)} {random.choice(last)}",
                      city, cities[city], signup.isoformat()))
cur.executemany("INSERT INTO customers VALUES (?,?,?,?,?)", customers)

# 3. Products
products = [
    (1, "Wireless Earbuds", "Electronics", 2499), (2, "Smart Watch", "Electronics", 5999),
    (3, "Power Bank", "Electronics", 1499), (4, "Bluetooth Speaker", "Electronics", 2999),
    (5, "Cotton T-Shirt", "Fashion", 599), (6, "Denim Jeans", "Fashion", 1799),
    (7, "Running Shoes", "Fashion", 3499), (8, "Hoodie", "Fashion", 1999),
    (9, "Mixer Grinder", "Home", 3299), (10, "Bedsheet Set", "Home", 1299),
    (11, "Water Bottle", "Home", 449), (12, "Desk Lamp", "Home", 899),
    (13, "Python Cookbook", "Books", 699), (14, "SQL Basics", "Books", 549),
    (15, "Data Science Handbook", "Books", 899), (16, "Notebook Pack", "Books", 249),
]
cur.executemany("INSERT INTO products VALUES (?,?,?,?)", products)

# 4. Orders and order items
statuses = ["Delivered"] * 85 + ["Cancelled"] * 8 + ["Returned"] * 7
start, end = date(2025, 1, 1), date(2026, 11, 30)
span = (end - start).days

item_id = 1
for oid in range(1, 2001):
    cid = random.randint(1, 200)
    odate = start + timedelta(days=random.randint(0, span))
    cur.execute("INSERT INTO orders VALUES (?,?,?,?)",
                (oid, cid, odate.isoformat(), random.choice(statuses)))
    for _ in range(random.randint(1, 3)):
        pid, _, _, price = random.choice(products)
        cur.execute("INSERT INTO order_items VALUES (?,?,?,?,?)",
                    (item_id, oid, pid, random.randint(1, 3), price))
        item_id += 1

conn.commit()
conn.close()
print("sales.db created successfully")