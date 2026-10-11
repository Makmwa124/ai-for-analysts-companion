-- Chapter 4 queries from AI for Analysts (Mathew Kariuki)
-- Run against data/saltbush.db

SELECT strftime('%Y-%m', o.order_ts) AS month,
       ROUND(SUM(oi.quantity * oi.unit_price
                 * (1 - oi.discount)), 2) AS revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status <> 'Cancelled'
  AND o.order_ts >= '2025-01-01'
  AND o.order_ts < '2026-01-01'
GROUP BY month
ORDER BY month;

SELECT ROUND(SUM(oi.quantity * oi.unit_price
                 * (1 - oi.discount)), 2) AS total_2025
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status <> 'Cancelled'
  AND o.order_ts >= '2025-01-01' AND o.order_ts < '2026-01-01';

SELECT p.category,
       ROUND(SUM(oi.quantity * oi.unit_price
                 * (1 - oi.discount)), 2) AS revenue,
       ROUND(100.0 * SUM(r.return_qty)
             / SUM(oi.quantity), 1) AS return_rate_pct
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
LEFT JOIN returns r ON r.order_id = oi.order_id
WHERE o.status <> 'Cancelled'
GROUP BY p.category
ORDER BY revenue DESC;

WITH r AS (
  SELECT order_id, product_id, SUM(return_qty) AS returned
  FROM returns
  GROUP BY order_id, product_id
)
SELECT p.category,
       ROUND(SUM(oi.quantity * oi.unit_price
                 * (1 - oi.discount)), 2) AS revenue,
       ROUND(100.0 * SUM(COALESCE(r.returned, 0))
             / SUM(oi.quantity), 1) AS return_rate_pct
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
LEFT JOIN r ON r.order_id = oi.order_id
           AND r.product_id = oi.product_id
WHERE o.status <> 'Cancelled'
GROUP BY p.category
ORDER BY revenue DESC;

SELECT ROUND(SUM(oi.quantity * oi.unit_price
                 * (1 - oi.discount)), 2) AS total_revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status <> 'Cancelled';

SELECT
  (SELECT COUNT(*) FROM order_items) AS items,
  (SELECT COUNT(*) FROM order_items oi
   LEFT JOIN returns r ON r.order_id = oi.order_id) AS after_join;

SELECT ROUND(100.0 * (SELECT SUM(return_qty) FROM returns)
       / (SELECT SUM(oi.quantity)
          FROM order_items oi
          JOIN orders o ON o.order_id = oi.order_id
          WHERE o.status <> 'Cancelled'), 1) AS overall_rate_pct;
