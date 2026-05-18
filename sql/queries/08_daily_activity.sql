SELECT
  strftime('%Y-%m', order_date) AS month,
  strftime('%w', order_date) AS weekday,
  COUNT(*) AS orders_count
FROM orders
GROUP BY month, weekday
ORDER BY month, weekday;
