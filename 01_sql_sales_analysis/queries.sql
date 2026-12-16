-- name: 1. Headline KPIs (delivered orders only)
SELECT COUNT(DISTINCT o.order_id) AS orders,
       COUNT(DISTINCT o.customer_id) AS customers,
       SUM(i.quantity * p.unit_price) AS revenue,
       ROUND(1.0 * SUM(i.quantity * p.unit_price) / COUNT(DISTINCT o.order_id)) AS avg_order_value
FROM orders o
JOIN order_items i ON i.order_id = o.order_id
JOIN products p ON p.product_id = i.product_id
WHERE o.status = 'Delivered';

-- name: 2. Monthly revenue and month-on-month growth
WITH monthly AS (
  SELECT strftime('%Y-%m', o.order_date) AS month, SUM(i.quantity * p.unit_price) AS revenue
  FROM orders o
  JOIN order_items i ON i.order_id = o.order_id
  JOIN products p ON p.product_id = i.product_id
  WHERE o.status = 'Delivered'
  GROUP BY month
)
SELECT month, revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
             / LAG(revenue) OVER (ORDER BY month), 1) AS mom_growth_pct
FROM monthly ORDER BY month;

-- name: 3. Revenue, profit and margin by category
SELECT p.category,
       SUM(i.quantity * p.unit_price) AS revenue,
       SUM(i.quantity * (p.unit_price - p.unit_cost)) AS profit,
       ROUND(100.0 * SUM(i.quantity * (p.unit_price - p.unit_cost))
             / SUM(i.quantity * p.unit_price), 1) AS margin_pct
FROM orders o
JOIN order_items i ON i.order_id = o.order_id
JOIN products p ON p.product_id = i.product_id
WHERE o.status = 'Delivered'
GROUP BY p.category ORDER BY revenue DESC;

-- name: 4. Top 3 products by profit within each category
WITH product_profit AS (
  SELECT p.category, p.product_name, SUM(i.quantity * (p.unit_price - p.unit_cost)) AS profit
  FROM orders o
  JOIN order_items i ON i.order_id = o.order_id
  JOIN products p ON p.product_id = i.product_id
  WHERE o.status = 'Delivered'
  GROUP BY p.category, p.product_name
), ranked AS (
  SELECT *, RANK() OVER (PARTITION BY category ORDER BY profit DESC) AS rnk FROM product_profit
)
SELECT category, rnk, product_name, profit FROM ranked WHERE rnk <= 3 ORDER BY category, rnk;

-- name: 5. Revenue by state
SELECT c.state, COUNT(DISTINCT o.order_id) AS orders, SUM(i.quantity * p.unit_price) AS revenue
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN order_items i ON i.order_id = o.order_id
JOIN products p ON p.product_id = i.product_id
WHERE o.status = 'Delivered'
GROUP BY c.state ORDER BY revenue DESC;

-- name: 6. Cancellation and return rate by payment method
SELECT payment_method, COUNT(*) AS orders,
       ROUND(100.0 * SUM(status = 'Cancelled') / COUNT(*), 1) AS cancel_pct,
       ROUND(100.0 * SUM(status = 'Returned') / COUNT(*), 1) AS return_pct
FROM orders GROUP BY payment_method ORDER BY cancel_pct DESC;

-- name: 7. One-time vs repeat customers
WITH per_customer AS (
  SELECT o.customer_id, COUNT(DISTINCT o.order_id) AS n_orders, SUM(i.quantity * p.unit_price) AS spend
  FROM orders o
  JOIN order_items i ON i.order_id = o.order_id
  JOIN products p ON p.product_id = i.product_id
  WHERE o.status = 'Delivered'
  GROUP BY o.customer_id
)
SELECT CASE WHEN n_orders = 1 THEN 'One-time' ELSE 'Repeat' END AS customer_type,
       COUNT(*) AS customers,
       ROUND(100.0 * SUM(spend) / (SELECT SUM(spend) FROM per_customer), 1) AS revenue_share_pct
FROM per_customer GROUP BY customer_type;

-- name: 8. RFM customer segments
WITH base AS (
  SELECT o.customer_id, MAX(o.order_date) AS last_order,
         COUNT(DISTINCT o.order_id) AS frequency, SUM(i.quantity * p.unit_price) AS monetary
  FROM orders o
  JOIN order_items i ON i.order_id = o.order_id
  JOIN products p ON p.product_id = i.product_id
  WHERE o.status = 'Delivered'
  GROUP BY o.customer_id
), scored AS (
  SELECT *, NTILE(4) OVER (ORDER BY last_order) AS r,
            NTILE(4) OVER (ORDER BY frequency) AS f,
            NTILE(4) OVER (ORDER BY monetary) AS m
  FROM base
), segmented AS (
  SELECT *, CASE
      WHEN r >= 3 AND f >= 3 AND m >= 3 THEN 'Champions'
      WHEN r <= 2 AND f >= 3 THEN 'At risk (was frequent)'
      WHEN r >= 3 AND f <= 2 THEN 'Recent, low frequency'
      WHEN r <= 2 AND f <= 2 THEN 'Dormant'
      ELSE 'Others' END AS segment
  FROM scored
)
SELECT segment, COUNT(*) AS customers, SUM(monetary) AS revenue
FROM segmented GROUP BY segment ORDER BY revenue DESC;
