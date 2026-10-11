-- Chapter 13 queries from AI for Analysts (Mathew Kariuki)
-- Run against data/saltbush.db

SELECT substr(signup_date, 1, 7) AS month,
       COUNT(*) AS new_customers
FROM customers
WHERE signup_date >= '2026-05-01'
  AND signup_date <  '2026-07-01'
GROUP BY month;

SELECT MAX(signup_date) AS latest_signup FROM customers;

SELECT COUNT(*) AS products_with_new_prices
FROM (
  SELECT oi.product_id, oi.unit_price
  FROM order_items oi JOIN orders o ON o.order_id = oi.order_id
  WHERE o.order_ts >= '2026-06-01' AND o.order_ts < '2026-07-01'
  EXCEPT
  SELECT oi.product_id, oi.unit_price
  FROM order_items oi JOIN orders o ON o.order_id = oi.order_id
  WHERE o.order_ts >= '2026-05-01' AND o.order_ts < '2026-06-01'
);

SELECT strftime('%Y-%m', order_ts) AS month,
       SUM(status = 'Cancelled') AS cancelled,
       COUNT(*) AS all_orders
FROM orders
WHERE order_ts >= '2026-05-01' AND order_ts < '2026-07-01'
GROUP BY month;
