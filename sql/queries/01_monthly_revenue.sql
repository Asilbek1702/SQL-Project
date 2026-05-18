SELECT
  strftime('%Y-%m', o.order_date) AS month,
  ROUND(SUM(o.quantity * p.price), 2) AS revenue,
  ROUND(
    100.0 * (
      SUM(o.quantity * p.price) - LAG(SUM(o.quantity * p.price)) OVER (ORDER BY strftime('%Y-%m', o.order_date))
    ) / NULLIF(LAG(SUM(o.quantity * p.price)) OVER (ORDER BY strftime('%Y-%m', o.order_date)), 0),
    2
  ) AS mom_growth_pct
FROM orders o
JOIN products p ON p.id = o.product_id
WHERE o.status = 'completed'
GROUP BY month
ORDER BY month;
