import random
import sqlite3
from contextlib import closing

statuses = ["processing", "shipped, arriving Thursday", "delayed, arriving Friday",
            "delivered yesterday", "cancelled"]

orders = [(str(i), random.choice(statuses)) for i in range(4501, 4601)]   # 4501 to 4600

with closing(sqlite3.connect("orders.db")) as db, db:
    db.execute("CREATE TABLE IF NOT EXISTS orders (id TEXT PRIMARY KEY, status TEXT)")
    db.execute("DELETE FROM orders")    # clear old test rows
    db.executemany("INSERT INTO orders VALUES (?, ?)", orders)
    db.execute("UPDATE orders SET status = 'delayed, arriving Friday' WHERE id = '4521'")

print("Saved 100 orders")