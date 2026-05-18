SELECT
  p.name,
  p.category,
  SUM(o.quantity) AS units_sold,
  ROUND(SUM(o.quantity * p.price), 2) AS revenue
FROM orders o
JOIN products p ON p.id = o.product_id
WHERE o.status = 'completed'
GROUP BY p.id, p.name, p.category
ORDER BY revenue DESC
LIMIT 10;
