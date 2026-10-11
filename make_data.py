"""Regenerate the practice data for AI for Analysts.

Saltbush Outfitters is a fictional Adelaide online outdoor-gear retailer.
Every person, email address and business in this data is invented.

Run from the top level of the companion folder:  python make_data.py
"""
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(18)
DATA = Path("data")
DATA.mkdir(exist_ok=True)

# ---------------------------------------------------------------- products
products = pd.DataFrame(
    [
        ("P01", "Trailhead 45L Pack", "Packs", 92.0, 189.0),
        ("P02", "Daypack 22L", "Packs", 31.0, 69.0),
        ("P03", "Ridgeline 2P Tent", "Tents", 168.0, 349.0),
        ("P04", "Bivvy Solo Tent", "Tents", 81.0, 179.0),
        ("P05", "Coorong -5C Sleeping Bag", "Sleeping", 74.0, 159.0),
        ("P06", "Flinders Self-Inflating Mat", "Sleeping", 38.0, 89.0),
        ("P07", "Merino Base Layer Top", "Clothing", 29.0, 79.0),
        ("P08", "Storm Shell Jacket", "Clothing", 96.0, 249.0),
        ("P09", "Trail Runner Shoes", "Footwear", 62.0, 169.0),
        ("P10", "Hiking Boots Mid", "Footwear", 88.0, 229.0),
        ("P11", "Titanium Cook Pot", "Camp Kitchen", 19.0, 54.0),
        ("P12", "Canister Stove", "Camp Kitchen", 27.0, 64.0),
        ("P13", "Water Filter Bottle", "Accessories", 14.0, 39.0),
        ("P14", "Head Torch 400lm", "Accessories", 17.0, 49.0),
        ("P15", "Trekking Poles (pair)", "Accessories", 33.0, 89.0),
    ],
    columns=["product_id", "product_name", "category", "unit_cost", "list_price"],
)

# ---------------------------------------------------------------- customers
first = ["Olivia", "Jack", "Mia", "Noah", "Charlotte", "Liam", "Amelia", "Oliver",
         "Isla", "William", "Ava", "Thomas", "Grace", "James", "Chloe", "Lucas",
         "Priya", "Arjun", "Mei", "Wei", "Amina", "Kofi", "Sofia", "Mateo",
         "Hannah", "Ethan", "Zara", "Ryan", "Leila", "Sam"]
last = ["Nguyen", "Smith", "Wilson", "Brown", "Taylor", "Kelly", "Patel", "Singh",
        "Chen", "Wang", "Mwangi", "Otieno", "Rossi", "Murphy", "Walker", "Harris",
        "Lee", "Martin", "Clarke", "Young", "Khan", "Hughes", "Russo", "Evans"]
states = ["SA", "VIC", "NSW", "QLD", "WA", "TAS", "NT", "ACT"]
state_p = [0.38, 0.18, 0.17, 0.11, 0.08, 0.04, 0.02, 0.02]
postcode_base = {"SA": 5000, "VIC": 3000, "NSW": 2000, "QLD": 4000,
                 "WA": 6000, "TAS": 7000, "NT": 800, "ACT": 2600}

N_CUST = 2400
cust_state = rng.choice(states, N_CUST, p=state_p)
fn = rng.choice(first, N_CUST)
ln = rng.choice(last, N_CUST)
signup = pd.to_datetime("2023-07-01") + pd.to_timedelta(
    rng.integers(0, 1080, N_CUST), unit="D")
customers = pd.DataFrame({
    "customer_id": [f"C{i:05d}" for i in range(1, N_CUST + 1)],
    "first_name": fn,
    "last_name": ln,
    "email": [f"{a.lower()}.{b.lower()}{i}@example.com"
              for i, (a, b) in enumerate(zip(fn, ln), start=1)],
    "state": cust_state,
    "postcode": [postcode_base[s] + int(rng.integers(0, 90)) for s in cust_state],
    "signup_date": signup.strftime("%Y-%m-%d"),
    "loyalty_tier": rng.choice(["Standard", "Silver", "Gold"], N_CUST, p=[0.62, 0.28, 0.10]),
})

# ---------------------------------------------------------------- orders
start, end = pd.Timestamp("2025-01-01"), pd.Timestamp("2026-06-30")
days = pd.date_range(start, end, freq="D")
rows = []
order_id = 500001
for d in days:
    # winter (May-Aug) is busier for outdoor gear; Black Friday spike
    base = 17 + 7 * np.cos((d.month - 7) / 12 * 2 * np.pi) + (0.09 * (d - start).days / 30)
    if d.month == 11 and 24 <= d.day <= 30:
        base *= 2.2
    if d.dayofweek >= 5:
        base *= 1.15
    n = rng.poisson(base)
    for _ in range(n):
        secs = int(rng.integers(0, 86400))
        ts = d + pd.Timedelta(seconds=secs)
        rows.append((order_id, ts.strftime("%Y-%m-%d %H:%M:%S")))
        order_id += 1

orders = pd.DataFrame(rows, columns=["order_id", "order_ts"])
n_orders = len(orders)
# repeat buyers: skewed customer choice
w = rng.pareto(1.6, N_CUST) + 1
orders["customer_id"] = rng.choice(customers["customer_id"], n_orders, p=w / w.sum())
orders["channel"] = rng.choice(["Web", "App", "Marketplace"], n_orders, p=[0.58, 0.27, 0.15])
orders["status"] = rng.choice(["Completed", "Cancelled"], n_orders, p=[0.965, 0.035])

# ---------------------------------------------------------------- order items
cat_weights = np.array([10, 9, 4, 3, 5, 6, 12, 6, 8, 5, 6, 5, 9, 10, 6], float)
item_rows = []
for oid, ch in zip(orders["order_id"], orders["channel"]):
    k = rng.choice([1, 2, 3, 4], p=[0.58, 0.27, 0.11, 0.04])
    picks = rng.choice(15, size=k, replace=False, p=cat_weights / cat_weights.sum())
    for p in picks:
        prod = products.iloc[p]
        qty = int(rng.choice([1, 1, 1, 1, 2, 2, 3]))
        disc = float(rng.choice([0, 0, 0, 0.1, 0.15, 0.2], p=[0.5, 0.2, 0.1, 0.1, 0.06, 0.04]))
        price = prod.list_price * (0.95 if ch == "Marketplace" else 1.0)
        item_rows.append((oid, prod.product_id, qty, round(price, 2), disc))
order_items = pd.DataFrame(item_rows, columns=["order_id", "product_id", "quantity",
                                               "unit_price", "discount"])

# ---------------------------------------------------------------- returns
ret_rate = {"Footwear": 0.16, "Clothing": 0.12, "Packs": 0.06, "Tents": 0.07,
            "Sleeping": 0.05, "Camp Kitchen": 0.03, "Accessories": 0.03}
oi = order_items.merge(products[["product_id", "category"]], on="product_id")
oi = oi.merge(orders[["order_id", "order_ts", "status", "channel"]], on="order_id")
oi = oi[oi["status"] == "Completed"]
chan_mult = oi["channel"].map({"Web": 1.0, "App": 0.9, "Marketplace": 1.5})
p_ret = oi["category"].map(ret_rate) * chan_mult
is_ret = rng.random(len(oi)) < p_ret
r = oi[is_ret].copy()
r["return_qty"] = [int(rng.integers(1, q + 1)) for q in r["quantity"]]
r["return_date"] = (pd.to_datetime(r["order_ts"]).dt.normalize()
                    + pd.to_timedelta(rng.integers(5, 40, len(r)), unit="D")).dt.strftime("%Y-%m-%d")
reasons = {
    "Footwear": ["Wrong size", "Wrong size", "Wrong size", "Uncomfortable", "Faulty"],
    "Clothing": ["Wrong size", "Wrong size", "Not as described", "Changed mind"],
}
r["reason"] = [rng.choice(reasons.get(c, ["Faulty", "Changed mind", "Not as described", "Arrived damaged"]))
               for c in r["category"]]
returns = r[["order_id", "product_id", "return_qty", "return_date", "reason"]].reset_index(drop=True)
returns.insert(0, "return_id", [f"R{i:05d}" for i in range(1, len(returns) + 1)])

# ---------------------------------------------------------------- email opt-outs (with NULLs: a trap)
opt = rng.choice(customers["customer_id"], 260, replace=False).tolist()
opt += [None] * 6     # rows from a web form where the customer id failed to match
email_optouts = pd.DataFrame({
    "customer_id": opt,
    "optout_date": (pd.Timestamp("2025-01-01") + pd.to_timedelta(
        rng.integers(0, 540, len(opt)), unit="D")).strftime("%Y-%m-%d"),
})

# ---------------------------------------------------------------- write SQLite + CSV
db = DATA / "saltbush.db"
if db.exists():
    db.unlink()
con = sqlite3.connect(db)
products.to_sql("products", con, index=False)
customers.to_sql("customers", con, index=False)
orders.to_sql("orders", con, index=False)
order_items.to_sql("order_items", con, index=False)
returns.to_sql("returns", con, index=False)
email_optouts.to_sql("email_optouts", con, index=False)
con.commit()
con.close()

for name, df in [("products", products), ("customers", customers), ("orders", orders),
                 ("order_items", order_items), ("returns", returns),
                 ("email_optouts", email_optouts)]:
    df.to_csv(DATA / f"{name}.csv", index=False)

# ---------------------------------------------------------------- messy CRM export (Chapter 6)
m = customers.sample(400, random_state=7).copy()
m = m.drop(columns=["first_name", "last_name"])
m["postcode"] = m["postcode"].astype(str).str.zfill(4)
m["signup_date"] = pd.to_datetime(m["signup_date"]).dt.strftime("%d/%m/%Y")
odd = m.sample(30, random_state=1).index
m.loc[odd, "signup_date"] = pd.to_datetime(m.loc[odd, "signup_date"], format="%d/%m/%Y").dt.strftime("%Y-%m-%d")
ltv = rng.gamma(2.0, 260, len(m)).round(2)
m["lifetime_value"] = [f"${v:,.2f}" if i % 3 == 0 else f"{v:.2f}" for i, v in enumerate(ltv)]
st_map = {"SA": ["SA", "SA", "South Australia", "sa", " SA"], "VIC": ["VIC", "Vic", "Victoria"],
          "NSW": ["NSW", "N.S.W.", "nsw"]}
m["state"] = [rng.choice(st_map.get(s, [s])) for s in m["state"]]
dups = m.sample(12, random_state=3).copy()
dups["email"] = [e.upper() if i % 2 else f" {e} " for i, e in enumerate(dups["email"])]
m = pd.concat([m, dups]).sample(frac=1, random_state=11).reset_index(drop=True)
m.to_csv(DATA / "crm_export_messy.csv", index=False)

print("orders", len(orders), "items", len(order_items), "returns", len(returns))

# ---------------------------------------------------------------- Chapter 8 workbook
import datetime as dt
from openpyxl import Workbook

con = sqlite3.connect(db)
wk = pd.read_sql("""
SELECT o.order_id, o.order_ts, o.channel,
       ROUND(SUM(oi.quantity * oi.unit_price * (1 - oi.discount)), 2) AS revenue
FROM orders o JOIN order_items oi USING (order_id)
WHERE o.status = 'Completed'
  AND o.order_ts >= '2026-05-01' AND o.order_ts < '2026-07-01'
GROUP BY o.order_id ORDER BY o.order_id""", con)
con.close()
wk["order_ts"] = pd.to_datetime(wk["order_ts"])
wb = Workbook()
ws = wb.active
ws.title = "Orders"
ws.append(["order_id", "order_ts", "channel", "revenue"])
for r in wk.itertuples(index=False):
    ws.append([r.order_id, r.order_ts.to_pydatetime(), r.channel, r.revenue])
for c in ws["B"][1:]:
    c.number_format = "dd/mm/yyyy hh:mm"
s = wb.create_sheet("Summary")
s["A1"], s["B1"], s["C1"] = "Month start", "Model formula", "Corrected formula"
for i, d in enumerate([dt.date(2026, 5, 1), dt.date(2026, 6, 1)], start=2):
    s[f"A{i}"] = d
    s[f"A{i}"].number_format = "dd/mm/yyyy"
    s[f"B{i}"] = f'=SUMIFS(Orders!D:D,Orders!B:B,">="&A{i},Orders!B:B,"<="&EOMONTH(A{i},0))'
    s[f"C{i}"] = f'=SUMIFS(Orders!D:D,Orders!B:B,">="&A{i},Orders!B:B,"<"&EOMONTH(A{i},0)+1)'
wb.save(DATA / "may_june_orders.xlsx")
