# Chapter 2 code from AI for Analysts (Mathew Kariuki)
# Run from the top level of the companion folder.

import pandas as pd
import sqlite3
pd.set_option("display.width", 70)
pd.set_option("display.max_columns", 10)

import textwrap

con = sqlite3.connect("data/saltbush.db")
tables = pd.read_sql(
    "SELECT name FROM sqlite_master WHERE type = 'table'", con)

for t in tables["name"]:
    cols = pd.read_sql(f"PRAGMA table_info({t})", con)
    desc = ", ".join(cols["name"] + " " + cols["type"])
    print(textwrap.fill(f"{t}({desc})", 64,
                        subsequent_indent="    "))


crm = pd.read_csv("data/crm_export_messy.csv", dtype=str)
print(crm.head())


import hashlib

SALT = "change-me-and-keep-me-private"

def token(value, prefix):
    if pd.isna(value):
        return value
    clean = str(value).strip().lower()
    h = hashlib.sha256((SALT + clean).encode()).hexdigest()
    return f"{prefix}_{h[:8]}"

masked = crm.head().copy()
masked["customer_id"] = masked["customer_id"].map(
    lambda v: token(v, "cust"))
masked["email"] = masked["email"].map(lambda v: token(v, "email"))
print(masked[["customer_id", "email", "state", "signup_date"]])


returns = pd.read_sql(
    """SELECT c.state, COUNT(*) AS returns,
              COUNT(DISTINCT c.customer_id) AS customers
       FROM returns r
       JOIN orders o ON o.order_id = r.order_id
       JOIN customers c ON c.customer_id = o.customer_id
       GROUP BY c.state ORDER BY returns DESC""", con)
returns["safe_to_share"] = returns["customers"] >= 10
print(returns)


import os
# The password lives in an environment variable, not the script
password = os.environ.get("WAREHOUSE_PASSWORD")
