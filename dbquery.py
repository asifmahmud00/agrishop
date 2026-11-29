

# import sqlite3

# conn = sqlite3.connect("agrishop.db")
# cursor = conn.cursor()

# cursor.execute("SELECT * FROM products")

# rows = cursor.fetchall()

# for row in rows:
#     print(row)

# conn.close()


import sqlite3

conn = sqlite3.connect("agrishop.db")
cursor = conn.cursor()


cursor = conn.cursor()

cursor.execute("PRAGMA table_info(customers)")
columns = [row[1] for row in cursor.fetchall()]

if "existing_due" not in columns:
    cursor.execute("""
        ALTER TABLE customers
        ADD COLUMN existing_due REAL DEFAULT 0
    """)

conn.close()