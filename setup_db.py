import sqlite3
from datetime import date

DB_PATH = "ecommerce.db"


def create_tables(conn: sqlite3.Connection):
    cur = conn.cursor()
    cur.execute("PRAGMA foreign_keys = ON;")

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            join_date TEXT NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            category TEXT
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            amount REAL NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY(order_id) REFERENCES orders(id),
            FOREIGN KEY(product_id) REFERENCES products(id)
        )
        """
    )

    conn.commit()


def seed_data(conn: sqlite3.Connection):
    cur = conn.cursor()

    users = [
        (1, "Alice Johnson", "2019-03-14"),
        (2, "Bob Smith", "2020-07-22"),
        (3, "Carla Gomez", "2021-11-01"),
        (4, "Daniel Lee", "2022-01-17"),
        (5, "Emily Zhang", "2023-06-30"),
    ]

    products = [
        (1, "Wireless Mouse", 29.99, "Electronics"),
        (2, "USB-C Charging Cable", 12.49, "Electronics"),
        (3, "Water Bottle 750ml", 19.95, "Home"),
        (4, "Bluetooth Headphones", 89.00, "Electronics"),
        (5, "Yoga Mat", 25.00, "Sports"),
        (6, "Stainless Steel Knife Set", 79.99, "Home"),
        (7, "LED Desk Lamp", 34.50, "Home"),
    ]

    orders = [
        (1, 1, "2023-11-02", 42.48),  # Mouse + Cable
        (2, 2, "2023-11-05", 89.00),  # Headphones
        (3, 3, "2023-12-01", 79.99),  # Knife set
        (4, 1, "2024-01-15", 25.00),  # Yoga mat
        (5, 5, "2024-05-20", 34.50),  # LED desk lamp
    ]

    order_items = [
        (1, 1, 1, 1),  # order 1: Wireless Mouse x1
        (2, 1, 2, 1),  # order 1: USB-C Cable x1
        (3, 2, 4, 1),  # order 2: Bluetooth Headphones x1
        (4, 3, 6, 1),  # order 3: Knife Set x1
        (5, 4, 5, 1),  # order 4: Yoga Mat x1
        (6, 5, 7, 1),  # order 5: LED Desk Lamp x1
    ]

    # Use INSERT OR IGNORE so re-running the script doesn't duplicate rows
    cur.executemany(
        "INSERT OR IGNORE INTO users (id, name, join_date) VALUES (?, ?, ?)", users
    )

    cur.executemany(
        "INSERT OR IGNORE INTO products (id, name, price, category) VALUES (?, ?, ?, ?)", products
    )

    cur.executemany(
        "INSERT OR IGNORE INTO orders (id, user_id, date, amount) VALUES (?, ?, ?, ?)", orders
    )

    cur.executemany(
        "INSERT OR IGNORE INTO order_items (id, order_id, product_id, quantity) VALUES (?, ?, ?, ?)", order_items
    )

    conn.commit()


def print_summary(conn: sqlite3.Connection):
    cur = conn.cursor()
    tables = ["users", "products", "orders", "order_items"]
    print("Database summary (row counts):")
    for t in tables:
        cur.execute(f"SELECT COUNT(*) FROM {t}")
        count = cur.fetchone()[0]
        print(f" - {t}: {count}")


def main():
    conn = sqlite3.connect(DB_PATH)
    try:
        create_tables(conn)
        seed_data(conn)
        print(f"Created/updated database: {DB_PATH}")
        print_summary(conn)
    finally:
        conn.close()


if __name__ == "__main__":
    main()