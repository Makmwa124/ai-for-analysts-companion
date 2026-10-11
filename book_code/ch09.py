# Chapter 9 code from AI for Analysts (Mathew Kariuki)
# Run from the top level of the companion folder.

import pandas as pd
import sqlite3
pd.set_option("display.width", 70)
pd.set_option("display.max_columns", 10)

con = sqlite3.connect("data/saltbush.db")
products = pd.read_sql("SELECT * FROM products", con)
print(products["product_name"].head(6).to_string())


rating = products["product_name"].str.extract(r"(\d+)C")
print(rating.dropna())


rating = products["product_name"].str.extract(r"(-?\d+)\s?C\b")
print(rating.dropna())


lines = pd.read_sql("""
SELECT o.order_ts,
       oi.quantity * oi.unit_price * (1 - oi.discount) AS revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status = 'Completed'
  AND o.order_ts >= '2025-07-01'
  AND o.order_ts <  '2026-07-01'""", con)

lines["month"] = (pd.to_datetime(lines["order_ts"])
                  .dt.strftime("%b"))
monthly = lines.groupby("month")["revenue"].sum()
print(monthly.round(0))


import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

ts = pd.to_datetime(lines["order_ts"])
monthly = lines.groupby(ts.dt.to_period("M"))["revenue"].sum()

fig, ax = plt.subplots(figsize=(6, 3))
ax.bar(monthly.index.strftime("%b"), monthly / 1000,
       color="#4b2e6f")
ax.set_ylabel("Revenue ($ thousand)")
ax.set_title("Monthly revenue, FY2025-26", loc="left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
Path("output").mkdir(exist_ok=True)
fig.savefig("output/fy26_revenue.png", dpi=200)
print(monthly.round(0).tail(3))


from datetime import date

def fy_label(d):
    year = d.year if d.month >= 7 else d.year - 1
    return f"FY{year}"


cases = {
    date(2025, 7, 1): "FY2026",
    date(2026, 6, 30): "FY2026",
    date(2025, 6, 30): "FY2025",
    date(2026, 1, 15): "FY2026",
}

def run_tests(func):
    for d, expected in cases.items():
        got = func(d)
        flag = "ok  " if got == expected else "FAIL"
        print(f"{flag} {d}  expected {expected}, got {got}")

run_tests(fy_label)


def fy_label(d):
    year = d.year + 1 if d.month >= 7 else d.year
    return f"FY{year}"

run_tests(fy_label)
