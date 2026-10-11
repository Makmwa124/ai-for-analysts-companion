# Chapter 10 code from AI for Analysts (Mathew Kariuki)
# Run from the top level of the companion folder.

import pandas as pd
import sqlite3
pd.set_option("display.width", 70)
pd.set_option("display.max_columns", 10)

con = sqlite3.connect("data/saltbush.db")
lines = pd.read_sql("""
WITH r AS (SELECT order_id, product_id,
                  SUM(return_qty) AS returned
           FROM returns GROUP BY order_id, product_id)
SELECT o.channel, p.category, oi.quantity,
       COALESCE(r.returned, 0) AS returned
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
LEFT JOIN r ON r.order_id = oi.order_id
           AND r.product_id = oi.product_id
WHERE o.status = 'Completed'""", con)

by_channel = lines.groupby("channel")[["quantity",
                                       "returned"]].sum()
by_channel["rate_pct"] = (100 * by_channel["returned"]
                          / by_channel["quantity"]).round(2)
print(by_channel)


t = lines.pivot_table(index="category", columns="channel",
                      values=["returned", "quantity"],
                      aggfunc="sum")
within = (100 * t["returned"] / t["quantity"]).round(1)
print(within)


from scipy.stats import chi2_contingency

lines["any_return"] = lines["returned"] > 0
table = pd.crosstab(lines["channel"], lines["any_return"])
print(table)
chi2, p, dof, _ = chi2_contingency(table)
print(f"chi-square = {chi2:.1f}, dof = {dof}, p = {p:.1e}")


naive = by_channel["rate_pct"].mean()
pooled = (100 * by_channel["returned"].sum()
          / by_channel["quantity"].sum())
print(f"average of the rates: {naive:.2f}%")
print(f"actual overall rate:  {pooled:.2f}%")
