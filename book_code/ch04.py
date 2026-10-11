# Chapter 4 code from AI for Analysts (Mathew Kariuki)
# Run from the top level of the companion folder.

import pandas as pd
import sqlite3
pd.set_option("display.width", 70)
pd.set_option("display.max_columns", 10)

con = sqlite3.connect("data/saltbush.db")
n = pd.read_sql("SELECT COUNT(*) AS orders FROM orders", con)
print(n)


items = pd.read_sql("SELECT * FROM order_items", con)
orders = pd.read_sql("SELECT * FROM orders", con)
df = items.merge(orders, on="order_id", validate="many_to_one")
df = df[df["status"] != "Cancelled"]
df = df[df["order_ts"].str.startswith("2025")]
rev = df["quantity"] * df["unit_price"] * (1 - df["discount"])
print(f"{rev.sum():,.2f}")
