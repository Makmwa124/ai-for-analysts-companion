-- Chapter 5 queries from AI for Analysts (Mathew Kariuki)
-- Run against data/saltbush.db

SELECT DATE_TRUNC('month', order_ts) AS month,
       COUNT(*) AS orders
FROM orders
WHERE order_ts >= '2026-01-01'
GROUP BY 1;

SELECT COUNT(*) AS june_orders
FROM orders
WHERE order_ts BETWEEN '2026-06-01' AND '2026-06-30';

SELECT COUNT(*) AS june_orders
FROM orders
WHERE order_ts >= '2026-06-01'
  AND order_ts <  '2026-07-01';

SELECT COUNT(*) AS can_email
FROM customers
WHERE customer_id NOT IN (SELECT customer_id
                          FROM email_optouts);

SELECT COUNT(*) AS can_email
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM email_optouts e
                  WHERE e.customer_id = c.customer_id);

SELECT SUM(r.return_qty) / SUM(oi.quantity) AS return_fraction
FROM (SELECT SUM(return_qty) AS return_qty FROM returns) r,
     (SELECT SUM(quantity) AS quantity FROM order_items) oi;

SELECT ROUND(100.0 * r.return_qty / oi.quantity, 2) AS return_pct
FROM (SELECT SUM(return_qty) AS return_qty FROM returns) r,
     (SELECT SUM(quantity) AS quantity FROM order_items) oi;

SELECT COUNT(*) AS customers
FROM orders
WHERE order_ts >= '2026-06-01' AND order_ts < '2026-07-01'
  AND status = 'Completed';

SELECT COUNT(DISTINCT customer_id) AS customers
FROM orders
WHERE order_ts >= '2026-06-01' AND order_ts < '2026-07-01'
  AND status = 'Completed';

SELECT ROUND(AVG(oi.quantity * oi.unit_price
                 * (1 - oi.discount)), 2) AS avg_order_value
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
WHERE o.status <> 'Cancelled';

SELECT ROUND(AVG(order_value), 2) AS avg_order_value
FROM (SELECT oi.order_id,
             SUM(oi.quantity * oi.unit_price
                 * (1 - oi.discount)) AS order_value
      FROM order_items oi
      JOIN orders o ON o.order_id = oi.order_id
      WHERE o.status <> 'Cancelled'
      GROUP BY oi.order_id);

SELECT COUNT(*) AS customers_listed
FROM (
  SELECT c.customer_id, COUNT(o.order_id) AS orders_2026
  FROM customers c
  LEFT JOIN orders o ON o.customer_id = c.customer_id
  WHERE o.order_ts >= '2026-01-01'
  GROUP BY c.customer_id
);

SELECT COUNT(*) AS customers_listed,
       SUM(orders_2026 = 0) AS with_no_2026_orders
FROM (
  SELECT c.customer_id, COUNT(o.order_id) AS orders_2026
  FROM customers c
  LEFT JOIN orders o ON o.customer_id = c.customer_id
                    AND o.order_ts >= '2026-01-01'
  GROUP BY c.customer_id
);

SELECT COUNT(*) AS not_cancelled
FROM orders
WHERE status <> 'cancelled';

SELECT COUNT(*) AS not_cancelled
FROM orders
WHERE status <> 'Cancelled';

SELECT p.category, p.product_name,
       ROUND(SUM(oi.quantity * oi.unit_price
                 * (1 - oi.discount)), 0) AS revenue
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
WHERE o.status <> 'Cancelled'
GROUP BY p.category, p.product_name
ORDER BY revenue DESC
LIMIT 2;

WITH sales AS (
  SELECT p.category, p.product_name,
         ROUND(SUM(oi.quantity * oi.unit_price
                   * (1 - oi.discount)), 0) AS revenue
  FROM order_items oi
  JOIN orders o ON o.order_id = oi.order_id
  JOIN products p ON p.product_id = oi.product_id
  WHERE o.status <> 'Cancelled'
  GROUP BY p.category, p.product_name
),
ranked AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY category
                               ORDER BY revenue DESC) AS rn
  FROM sales
)
SELECT category, product_name, revenue
FROM ranked
WHERE rn <= 2
ORDER BY category, rn;
