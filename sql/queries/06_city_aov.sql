SELECT
  u.city,
  COUNT(o.id) AS completed_orders,
  ROUND(AVG(o.quantity * p.price), 2) AS average_order_value
FROM orders o
JOIN users u ON u.id = o.user_id
JOIN products p ON p.id = o.product_id
WHERE o.status = 'completed'
GROUP BY u.city
ORDER BY average_order_value DESC;
