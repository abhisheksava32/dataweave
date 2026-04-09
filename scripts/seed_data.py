"""Generate sample data for testing pipelines."""

import os
import random
import string
from datetime import datetime, timedelta

import pandas as pd

NAMES = [
    "Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace",
    "Hank", "Ivy", "Jack", "Karen", "Leo", "Mona", "Nick", "Olivia",
]

CITIES = [
    "Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata",
    "Hyderabad", "Pune", "Ahmedabad", "Jaipur", "Lucknow",
]

CATEGORIES = ["Electronics", "Clothing", "Food", "Books", "Sports", "Home"]


def generate_customers(n=100):
    rows = []
    for i in range(n):
        name = random.choice(NAMES) + " " + random.choice(string.ascii_uppercase) + "."
        rows.append({
            "customer_id": i + 1,
            "name": name,
            "email": f"user{i+1}@example.com",
            "city": random.choice(CITIES),
            "age": random.randint(18, 70),
            "registered_at": (
                datetime(2024, 1, 1) + timedelta(days=random.randint(0, 365))
            ).strftime("%Y-%m-%d"),
        })
    return pd.DataFrame(rows)


def generate_orders(n=500, customer_count=100):
    rows = []
    for i in range(n):
        rows.append({
            "order_id": i + 1,
            "customer_id": random.randint(1, customer_count),
            "product": f"Product_{random.randint(1, 50)}",
            "category": random.choice(CATEGORIES),
            "quantity": random.randint(1, 10),
            "price": round(random.uniform(10, 500), 2),
            "order_date": (
                datetime(2024, 6, 1) + timedelta(days=random.randint(0, 180))
            ).strftime("%Y-%m-%d"),
        })
    return pd.DataFrame(rows)


def main():
    output_dir = os.path.join(os.path.dirname(__file__), "..", "data", "sample")
    os.makedirs(output_dir, exist_ok=True)

    customers = generate_customers(100)
    customers.to_csv(os.path.join(output_dir, "customers.csv"), index=False)
    print(f"Generated {len(customers)} customers")

    orders = generate_orders(500, 100)
    orders.to_csv(os.path.join(output_dir, "orders.csv"), index=False)
    print(f"Generated {len(orders)} orders")


if __name__ == "__main__":
    main()
