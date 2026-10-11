# Chapter 11 code from AI for Analysts (Mathew Kariuki)
# Run from the top level of the companion folder.

import pandas as pd
import sqlite3
pd.set_option("display.width", 70)
pd.set_option("display.max_columns", 10)

con = sqlite3.connect("data/saltbush.db")
summary = pd.read_sql("""
WITH lines AS (
  SELECT strftime('%Y-%m', o.order_ts) AS month, o.order_id,
         o.customer_id, oi.quantity,
         oi.quantity * oi.unit_price * (1 - oi.discount)
           AS revenue
  FROM orders o
  JOIN order_items oi ON oi.order_id = o.order_id
  WHERE o.status = 'Completed'),
ret AS (
  SELECT strftime('%Y-%m', o.order_ts) AS month,
         SUM(r.return_qty) AS returned
  FROM returns r JOIN orders o ON o.order_id = r.order_id
  GROUP BY month)
SELECT l.month,
       ROUND(SUM(revenue), 0) AS revenue,
       COUNT(DISTINCT order_id) AS orders,
       COUNT(DISTINCT customer_id) AS customers,
       ROUND(SUM(revenue) / COUNT(DISTINCT order_id), 2) AS aov,
       ROUND(100.0 * ret.returned / SUM(quantity), 1)
         AS return_pct
FROM lines l JOIN ret ON ret.month = l.month
WHERE l.month IN ('2025-06', '2026-05', '2026-06')
GROUP BY l.month""", con).set_index("month")
print(summary)


import re

def allowed_numbers(df):
    vals = set()
    for col in df.columns:
        s = df[col]
        vals.update(s.round(2))
        for a in s.index:
            for b in s.index:
                if a != b:
                    vals.add(round(100 * (s[a] / s[b] - 1), 1))
                    vals.add(round(s[a] - s[b], 1))
    return vals

def check_numbers(text, df):
    ok = allowed_numbers(df)
    found = re.findall(r"\d[\d,]*\.?\d*", text)
    flagged = []
    for raw in found:
        raw = raw.rstrip(".,")
        x = float(raw.replace(",", ""))
        if not any(abs(x - v) < 0.051 for v in ok):
            flagged.append(raw)
    return flagged


draft = """June was our strongest month on record. Revenue rose
21.6% on May to $239,197, and was up 17.5% on June last year,
driven by the winter clearance campaign. Orders grew 17.4% to
808 and average order value increased to $296.04. 555
customers placed orders, including 212 first-time buyers. The
return rate fell to 6.7%, an improvement on May."""

print(check_numbers(draft, summary))


fixed = """June revenue was $239,197, the highest month since
January 2025: up 21.6% on May and 15.7% on June 2025. Orders
rose 17.4% on May to 808, and average order value rose to
$296.04 from $285.91. 555 customers ordered. The return rate
rose to 6.7% from 5.9% in May, though it was below June 2025
(7.1%). The increase is worth investigating."""

flags = check_numbers(fixed, summary)
print(flags)
