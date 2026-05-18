SELECT
  p.category,
  COUNT(o.id) AS orders_count,
  SUM(o.quantity) AS units_sold,
  ROUND(SUM(o.quantity * p.price), 2) AS revenue
FROM orders o
JOIN products p ON p.id = o.product_id
WHERE o.status = 'completed'
GROUP BY p.category
ORDER BY revenue DESC;
