import argparse
import json
import os
import random
from datetime import datetime, timedelta

from faker import Faker

fake = Faker("en_IN")

# It makes random generation reproducible
Faker.seed(42)
random.seed(42)

CITIES = [
    "Kochi",
    "Chennai",
    "Mumbai",
    "Bengaluru",
    "Hyderabad",
    "Delhi"
]

CUISINES = [
    "South Indian",
    "North Indian",
    "Chinese",
    "Biryani",
    "Pizza",
    "Desserts"
]

GOOD = [
    "Great food, arrived hot!", 
    "Loved the taste, fast delivery.", 
    "Fresh and tasty."]

BAD = [
    "Delivery was very late.", 
    "Food was cold and bland.", 
    "Wrong item delivered."
]

# This function saves data to a JSON file
def write_jsonl(path, word):
    os.makedirs(os.path.dirname(path), exist_ok = True)

    with open(path, 'w') as f:
        for r in word:
            f.write(json.dumps(r) + "\n")

# It intentionally adds duplicate records.dup_rate=0.02 means approximately 2%.
def messy(rows, dup_rate=0.02):
    extra = [dict(r) for r in rows if random.random() < dup_rate]
    return rows + extra

def make_customer(n):
    rows = []
    for i in range(1,n+1):
        rows.append({
            "customer_id": i,
            "name" : fake.name(),
            "city": None if random.random() <0.03 else random.choice(CITIES),
            "signup_date":str(
                fake.date_between(
                    start_date="-2y",
                    end_date="today"
                )
            )
        })
    return messy(rows)

def make_restaurants(n):
    rows = []

    for i in range(1, n+1):
        rows.append({
            "restaurant_id":i,
            "name":fake.company() + " Kitchen",
            "cuisine" : random.choice(CUISINES),
            "city" : random.choice(CITIES)
        })
    return rows

def make_orders(n, customers, restaurants, start):
    orders = []
    deliveries = []
    reviews = []

    for i in range(1, n+1):
        # Generates a random order time within a 6-hour period
        order_time = start + timedelta(seconds=random.randint(0,6*3600))
        status = random.choices(
            ["DELIVERED", "CANCELLED", "PLACED"], weights=[85,8,7]
        )[0]
        amount = round(random.uniform(120,1500), 2)
        if random.random() < 0.01:
            amount = None

        orders.append({
            "order_id": i,
            "customer_id": random.randint(1, customers),
            "restaurant_id": random.randint(1, restaurants),
            "order_time": order_time.isoformat(),
            "status": status,
            "amount": amount
        })
        
        if status == 'DELIVERED':
            picked = order_time + timedelta(minutes=random.randint(10,30))
            deliverd = picked + timedelta(minutes=random.randint(10, 60))
            deliveries.append({
                "order_id": i,
                "picked_time": picked.isoformat(),
                "delivered_time": deliverd.isoformat()
            })
            # This calculates the total time, If it exceeds 60 minutes, the order is considered late.
            late = (deliverd - order_time).total_seconds()/60>60
            if random.random() <0.04:
                reviews.append({
                    "order_id": i,
                    "rating": random.randint(1,2) if late else random.randint(3,5),
                    "review_text": random.choice(BAD if late else GOOD)
                })
    return orders, deliveries, reviews



def main():
    p=argparse.ArgumentParser()

    p.add_argument("--customers", type=int, default=10000)
    p.add_argument("--restaurants", type=int, default=100)
    p.add_argument("--orders", type=int, default=10000)
    p.add_argument("--batch", type=int, default=2000)
    p.add_argument("--out", default="data")

    a = p.parse_args()
    write_jsonl(f"{a.out}/customers/customers.jsonl", make_customer(a.customers))
    write_jsonl(f"{a.out}/restaurants/restaurants.jsonl", make_restaurants(a.restaurants))

    start = datetime(2026,12,1)
    done, file_no = 0,1

    while done < a.orders:
        size = min(a.batch, a.orders - done)
        o, d, r = make_orders(size, a.customers, a.restaurants, start)
        # shift order ids so they stay unique across batches
        for row in o:
            row["order_id"] += done
        for row in d:
            row["order_id"] += done
        for row in r:
            row["order_id"] += done
        tag = f"{file_no:04d}"
        write_jsonl(f"{a.out}/orders/orders_{tag}.json", messy(o))
        write_jsonl(f"{a.out}/deliveries/deliveries_{tag}.json", d)
        write_jsonl(f"{a.out}/reviews/reviews_{tag}.json", r)
        done += size
        file_no += 1
        start += timedelta(hours=6)
    print(f"Done: {a.orders} orders in {file_no - 1} files -> {a.out}/")


if __name__ == "__main__":
    main()


    



