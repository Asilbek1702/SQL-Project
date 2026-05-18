SELECT
  p.name,
  p.category,
  p.price,
  SUM(o.quantity) AS total_quantity
FROM orders o
JOIN products p ON p.id = o.product_id
WHERE o.status = 'completed'
GROUP BY p.id, p.name, p.category, p.price
ORDER BY total_quantity DESC;
