SELECT
  p.name,
  p.category,
  p.stock,
  COALESCE(SUM(o.quantity), 0) AS units_sold,
  ROUND(COALESCE(SUM(o.quantity), 0) * 1.0 / NULLIF(p.stock, 0), 2) AS sold_to_stock_ratio
FROM products p
LEFT JOIN orders o ON o.product_id = p.id AND o.status = 'completed'
GROUP BY p.id, p.name, p.category, p.stock
ORDER BY sold_to_stock_ratio DESC;
