import sqlite3

import os

DB_NAME = os.path.join(os.getcwd(), "agrishop.db")

def connect():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row   
    return conn

def create_tables():
    conn = connect()
    cursor = conn.cursor()

    # Customers table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT,
        address TEXT,
        photo_path TEXT,  
        existing_due REAL DEFAULT 0,     
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

     # Suppliers table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS "suppliers" (
        "id"	INTEGER,
        "supplier_name"	TEXT,
        "address"	TEXT,
        "phone"	TEXT,
        PRIMARY KEY("id" AUTOINCREMENT)
    )
    """)


    # Products table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS "products" (
        "id"	INTEGER,
        "name"	TEXT NOT NULL,
        "category"	TEXT,
        "low_stock_limit"	INTEGER DEFAULT 0,
        PRIMARY KEY("id" AUTOINCREMENT)
    )
    """)

    # Sales table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS "transaction_master" (
        "id"	INTEGER,
        "tdate"	TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        "in_out"	INTEGER,
        "supplier_id"	INTEGER,
        "customer_id"	INTEGER,
        PRIMARY KEY("id" AUTOINCREMENT),
        FOREIGN KEY(customer_id) REFERENCES customers(id),
        FOREIGN KEY(supplier_id) REFERENCES suppliers(id)

    )
    """)

    # Sale Items table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS "transaction_detail" (
        "id"	INTEGER,
        "transaction_master_id"	INTEGER,
        "product_id"	INTEGER,
        "quantity"	INTEGER,
        "unit_price"	REAL,
        "amount"	REAL,
        "is_empty"	INTEGER,
        "in_out"	INTEGER,
        PRIMARY KEY("id" AUTOINCREMENT)
    )
    """)

    # Payments table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS "payments" (
        "id"	INTEGER,
        "transaction_master_id"	INTEGER,
        "customer_id"	INTEGER,
        "supplier_id"	INTEGER,
        "deposit_amount"	REAL,
        "due_amount"	INTEGER,
        "date"	TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        "note"	TEXT,
        PRIMARY KEY("id" AUTOINCREMENT),
        FOREIGN KEY("customer_id") REFERENCES "customers"("id"),
        FOREIGN KEY("supplier_id") REFERENCES "suppliers"("id")
    )
    """)

    conn.commit()
    conn.close()
