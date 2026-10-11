-- Chapter 8 queries from AI for Analysts (Mathew Kariuki)
-- Run against data/saltbush.db

WITH f AS (
  SELECT customer_id, MIN(order_ts) AS first_ts
  FROM orders WHERE status = 'Completed'
  GROUP BY customer_id
),
r AS (
  SELECT f.customer_id,
         strftime('%Y-%m', f.first_ts) AS cohort,
         MAX(o.order_ts > datetime(f.first_ts, '+1 day')
             AND o.order_ts <= datetime(f.first_ts, '+90 days'))
           AS rep
  FROM f
  JOIN orders o ON o.customer_id = f.customer_id
               AND o.status = 'Completed'
  GROUP BY f.customer_id, cohort
)
SELECT cohort, COUNT(*) AS n, ROUND(100.0 * AVG(rep), 1) AS pct
FROM r
WHERE cohort >= '2025-07' AND cohort < '2026-01'
GROUP BY cohort;

SELECT c.loyalty_tier,
       COUNT(DISTINCT c.customer_id) AS customers,
       COUNT(o.order_id) AS orders,
       ROUND(1.0 * COUNT(o.order_id)
             / COUNT(DISTINCT c.customer_id), 2) AS per_customer
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
                  AND o.status = 'Completed'
GROUP BY c.loyalty_tier
ORDER BY c.loyalty_tier;
