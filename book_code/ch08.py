# Chapter 8 code from AI for Analysts (Mathew Kariuki)
# Run from the top level of the companion folder.

import pandas as pd
import sqlite3
pd.set_option("display.width", 70)
pd.set_option("display.max_columns", 10)

con = sqlite3.connect("data/saltbush.db")
customers = pd.read_sql("SELECT * FROM customers", con)
orders = pd.read_sql("SELECT * FROM orders", con)

done = orders[orders["status"] == "Completed"]
df = customers.merge(done, on="customer_id")
model = (df.groupby("loyalty_tier")
           .agg(customers=("customer_id", "nunique"),
                orders=("order_id", "count")))
model["per_customer"] = (model["orders"]
                         / model["customers"]).round(2)
print(model)


df = customers.merge(done, on="customer_id", how="left")
fixed = (df.groupby("loyalty_tier")
           .agg(customers=("customer_id", "nunique"),
                orders=("order_id", "count")))
fixed["per_customer"] = (fixed["orders"]
                         / fixed["customers"]).round(2)
print(fixed)


sql = """
SELECT c.loyalty_tier,
       COUNT(DISTINCT c.customer_id) AS customers,
       COUNT(o.order_id) AS orders,
       ROUND(1.0 * COUNT(o.order_id)
             / COUNT(DISTINCT c.customer_id), 2) AS per_customer
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
                  AND o.status = 'Completed'
GROUP BY c.loyalty_tier"""
expected = pd.read_sql(sql, con).set_index("loyalty_tier")

def same(a, b):
    a, b = a.sort_index(), b.sort_index()
    return a.shape == b.shape and (a.values == b.values).all()

print("model version matches:", same(expected, model))
print("fixed version matches:", same(expected, fixed))


xl = pd.read_excel("data/may_june_orders.xlsx",
                   sheet_name="Orders")
month = xl["order_ts"].dt.to_period("M")
print(xl.groupby(month)["revenue"].sum().round(2))
