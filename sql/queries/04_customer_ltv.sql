SELECT
  u.id,
  u.name,
  u.city,
  COUNT(o.id) AS completed_orders,
  ROUND(SUM(o.quantity * p.price), 2) AS ltv
FROM users u
JOIN orders o ON o.user_id = u.id
JOIN products p ON p.id = o.product_id
WHERE o.status = 'completed'
GROUP BY u.id, u.name, u.city
ORDER BY ltv DESC
LIMIT 20;
