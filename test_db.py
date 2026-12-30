
import sqlite3

conn = sqlite3.connect("retail.db")
cursor = conn.cursor()


query = """
SELECT
    products.product_name,
    SUM(sales.quantity) AS total_sold,
    SUM(sales.quantity * products.price) AS revenue
FROM sales
JOIN products
ON sales.product_id = products.product_id
GROUP BY products.product_name
ORDER BY revenue DESC
"""

cursor.execute(query)

results = cursor.fetchall()

print("PRODUCT SALES AND REVENUE:")

for product in results:
    print(product)


conn.close()
