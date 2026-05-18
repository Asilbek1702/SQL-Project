from __future__ import annotations

import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

from faker import Faker


ROOT_DIR = Path(__file__).resolve().parents[1]
DB_PATH = ROOT_DIR / "data" / "db.sqlite3"
SCHEMA_PATH = ROOT_DIR / "sql" / "schema.sql"

CITIES = [
    "Tashkent",
    "Samarkand",
    "Bukhara",
    "Namangan",
    "Andijan",
    "Fergana",
    "Nukus",
    "Qarshi",
]

CATEGORIES = {
    "Electronics": [
        ("Wireless Headphones", 79.90),
        ("Smart Watch", 129.00),
        ("USB-C Hub", 34.50),
        ("Portable Speaker", 55.00),
    ],
    "Home": [
        ("Coffee Grinder", 48.00),
        ("Desk Lamp", 27.90),
        ("Air Humidifier", 62.00),
        ("Storage Box", 15.00),
    ],
    "Sports": [
        ("Yoga Mat", 22.00),
        ("Running Bottle", 14.50),
        ("Fitness Band", 18.00),
        ("Dumbbell Set", 74.00),
    ],
    "Books": [
        ("SQL Handbook", 19.90),
        ("Python Analytics", 31.50),
        ("Product Thinking", 24.00),
        ("Data Storytelling", 28.00),
    ],
    "Beauty": [
        ("Face Serum", 21.90),
        ("Hair Dryer", 44.00),
        ("Travel Kit", 17.50),
        ("Body Lotion", 12.90),
    ],
}


def random_date(start: date, end: date) -> date:
    delta_days = (end - start).days
    return start + timedelta(days=random.randint(0, delta_days))


def seed_database(users_count: int = 240, orders_count: int = 1200) -> None:
    fake = Faker()
    random.seed(42)
    Faker.seed(42)

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

        today = date.today()
        start = today - timedelta(days=365)

        users = [
            (
                user_id,
                fake.name(),
                random.randint(18, 68),
                random.choice(CITIES),
                random_date(start - timedelta(days=180), today).isoformat(),
            )
            for user_id in range(1, users_count + 1)
        ]
        conn.executemany(
            "INSERT INTO users (id, name, age, city, registration_date) VALUES (?, ?, ?, ?, ?)",
            users,
        )

        products = []
        product_id = 1
        for category, items in CATEGORIES.items():
            for name, price in items:
                products.append((product_id, name, category, price, random.randint(20, 250)))
                product_id += 1
        conn.executemany(
            "INSERT INTO products (id, name, category, price, stock) VALUES (?, ?, ?, ?, ?)",
            products,
        )

        statuses = ["completed", "completed", "completed", "completed", "pending", "cancelled"]
        orders = []
        for order_id in range(1, orders_count + 1):
            product = random.choice(products)
            orders.append(
                (
                    order_id,
                    random.randint(1, users_count),
                    product[0],
                    random.randint(1, 5),
                    random_date(start, today).isoformat(),
                    random.choice(statuses),
                )
            )

        conn.executemany(
            """
            INSERT INTO orders (id, user_id, product_id, quantity, order_date, status)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            orders,
        )
        conn.commit()

    print(f"Created {DB_PATH} with {users_count} users, {len(products)} products, {orders_count} orders.")


if __name__ == "__main__":
    seed_database()
