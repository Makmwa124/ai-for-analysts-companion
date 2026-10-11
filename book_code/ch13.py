# Chapter 13 code from AI for Analysts (Mathew Kariuki)
# Run from the top level of the companion folder.

import pandas as pd
import sqlite3
pd.set_option("display.width", 70)
pd.set_option("display.max_columns", 10)

con = sqlite3.connect("data/saltbush.db")
orders = pd.read_sql("""
SELECT o.order_id, o.customer_id, o.channel,
       substr(o.order_ts, 1, 10) AS day,
       strftime('%Y-%m', o.order_ts) AS month,
       SUM(oi.quantity * oi.unit_price * (1 - oi.discount))
         AS value
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status = 'Completed'
GROUP BY o.order_id""", con)

may, jun = "2026-05", "2026-06"
m = orders[orders["month"].isin([may, jun])]
print(m.groupby("month")["value"].agg(["count", "sum", "mean"])
       .round(2))


s = m.groupby("month")["value"].agg(["count", "mean", "sum"])
n0, a0, r0 = s.loc[may]
n1, a1, r1 = s.loc[jun]

volume = (n1 - n0) * a0      # extra orders at May's average
value = n1 * (a1 - a0)       # June's orders at the higher average
print(f"total change:  {r1 - r0:10,.0f}")
print(f"from volume:   {volume:10,.0f}")
print(f"from value:    {value:10,.0f}")
print(f"check:         {volume + value:10,.0f}")


by_ch = (m.pivot_table(index="channel", columns="month",
                       values="value", aggfunc="count"))
by_ch["change"] = by_ch[jun] - by_ch[may]
print(by_ch)


daily = m.groupby(["month", "day"]).size()
print(daily.groupby("month").agg(["mean", "max"]).round(1))


first = orders.groupby("customer_id")["month"].min()
new = first[first.isin([may, jun])].value_counts().sort_index()
print(new)


# orders from customers whose first order was in an earlier month
repeat = m[m["month"] != m["customer_id"].map(first)]
per = repeat.groupby("month").agg(
    customers=("customer_id", "nunique"),
    orders=("order_id", "count"))
per["orders_each"] = (per["orders"] / per["customers"]).round(2)
print(per)


monthly = orders.groupby("month")["value"].sum()
for a, b in [("2025-05", "2025-06"), (may, jun)]:
    pct = 100 * (monthly[b] / monthly[a] - 1)
    print(f"{a} to {b}: {pct:+.1f}%")


import sys
sys.path.insert(0, "scripts")
from check_numbers import explain_numbers

memo = """June revenue rose $42,494 (21.6%) on May. About 80%
came from more orders (808 vs 688) and 20% from a higher
average order value ($296 vs $286). Most extra orders came
through the website (+75) and app (+30). New customers were
steady at about 40 a month; 515 existing customers ordered,
against 406 in May. Last year May to June rose 8%."""

facts = (orders.groupby("month")["value"]
         .agg(revenue="sum", orders="count", aov="mean")
         .loc[["2025-05", "2025-06", may, jun]].round(0))
explain_numbers(memo, facts)
