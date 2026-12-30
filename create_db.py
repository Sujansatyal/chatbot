
import sqlite3

# Create/connect to database
conn = sqlite3.connect("retail.db")

cursor = conn.cursor()

# Create products table
cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY,
    product_name TEXT NOT NULL,
    category TEXT,
    price REAL
)
""")

# Create sales table
cursor.execute("""
CREATE TABLE IF NOT EXISTS sales (
    sale_id INTEGER PRIMARY KEY,
    product_id INTEGER,
    quantity INTEGER,
    sale_date TEXT,
    FOREIGN KEY (product_id) REFERENCES products(product_id)
)
""")

# Insert sample products
products = [
    (1, "Samsung Galaxy A15", "Mobile", 25000),
    (2, "Redmi Note 13", "Mobile", 28000),
    (3, "HP Laptop", "Laptop", 85000),
    (4, "Wireless Mouse", "Accessories", 1200),
    (5, "Keyboard", "Accessories", 1800)
]

cursor.executemany("""
INSERT OR IGNORE INTO products
VALUES (?, ?, ?, ?)
""", products)

# Insert sample sales
sales = [
    (1, 1, 10, "2026-12-01"),
    (2, 2, 5, "2026-12-02"),
    (3, 3, 3, "2026-12-03"),
    (4, 4, 20, "2026-12-04"),
    (5, 5, 15, "2026-12-05"),
    (6, 1, 8, "2026-12-06"),
    (7, 2, 12, "2026-12-07")
]

cursor.executemany("""
INSERT OR IGNORE INTO sales
VALUES (?, ?, ?, ?)
""", sales)

conn.commit()
conn.close()

print("Retail database created successfully!")
