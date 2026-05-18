SELECT
  status,
  COUNT(*) AS orders_count,
  ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_pct
FROM orders
GROUP BY status
ORDER BY orders_count DESC;
