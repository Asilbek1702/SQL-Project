WITH customer_orders AS (
  SELECT
    user_id,
    strftime('%Y-%m', order_date) AS month,
    ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY order_date) AS order_number
  FROM orders
  WHERE status = 'completed'
)
SELECT
  month,
  SUM(CASE WHEN order_number = 1 THEN 1 ELSE 0 END) AS new_customers,
  SUM(CASE WHEN order_number > 1 THEN 1 ELSE 0 END) AS repeat_orders
FROM customer_orders
GROUP BY month
ORDER BY month;
