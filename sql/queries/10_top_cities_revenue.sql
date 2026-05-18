SELECT
  u.city,
  COUNT(DISTINCT u.id) AS customers,
  COUNT(o.id) AS completed_orders,
  ROUND(SUM(o.quantity * p.price), 2) AS revenue
FROM orders o
JOIN users u ON u.id = o.user_id
JOIN products p ON p.id = o.product_id
WHERE o.status = 'completed'
GROUP BY u.city
ORDER BY revenue DESC;
