# Chapter 12 code from AI for Analysts (Mathew Kariuki)
# Run from the top level of the companion folder.

import pandas as pd
import sqlite3
pd.set_option("display.width", 70)
pd.set_option("display.max_columns", 10)

def reconcile(label, a, b, tol=0.01):
    diff = a - b
    status = "OK" if abs(diff) <= tol else "MISMATCH"
    print(f"{status}: {label}")
    print(f"  {a:,.2f} vs {b:,.2f} (diff {diff:,.2f})")
    return status == "OK"


total = 2909353.40
reconcile("wrong category query", 2936105.32, total)
reconcile("fixed category query", 2909353.39, total)


import textwrap

con = sqlite3.connect("data/saltbush.db")
items = pd.read_sql("SELECT * FROM order_items", con)
returns = pd.read_sql("SELECT * FROM returns", con)

try:
    items.merge(returns, on="order_id", how="left",
                validate="many_to_one")
except Exception as e:
    print(type(e).__name__)
    print(textwrap.fill(str(e).splitlines()[0], 52))


m = items.merge(returns, on=["order_id", "product_id"],
                how="left", validate="one_to_one")
print(len(items), len(m))


def count_rows(sql, con):
    q = f"SELECT COUNT(*) AS n FROM ({sql})"
    return pd.read_sql(q, con)["n"].iloc[0]

sql = """SELECT oi.* FROM order_items oi
         LEFT JOIN returns r ON r.order_id = oi.order_id"""
print(count_rows(sql, con), "rows; expected", len(items))


def avg_order_value(lines):
    value = lines["quantity"] * lines["unit_price"]
    return value.mean()


test = pd.DataFrame({
    "order_id":   [1, 2, 2, 3],
    "quantity":   [1, 1, 2, 1],
    "unit_price": [100.0, 100.0, 100.0, 200.0],
})
print(avg_order_value(test))


def avg_order_value(lines):
    value = lines["quantity"] * lines["unit_price"]
    return value.groupby(lines["order_id"]).sum().mean()

assert avg_order_value(test) == 200
print("passes")


raw = pd.read_csv("data/crm_export_messy.csv", dtype=str)

clean = raw.copy()
clean["signup_date"] = pd.to_datetime(clean["signup_date"],
                                      errors="coerce")
clean["lifetime_value"] = pd.to_numeric(
    clean["lifetime_value"].str.replace("$", ""),
    errors="coerce")

profile = pd.DataFrame({"missing_before": raw.isna().sum(),
                        "missing_after": clean.isna().sum()})
print(profile)
