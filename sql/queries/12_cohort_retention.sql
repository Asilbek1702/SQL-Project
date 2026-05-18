WITH first_orders AS (
  SELECT user_id, MIN(strftime('%Y-%m', order_date)) AS cohort_month
  FROM orders
  WHERE status = 'completed'
  GROUP BY user_id
),
activity AS (
  SELECT DISTINCT user_id, strftime('%Y-%m', order_date) AS activity_month
  FROM orders
  WHERE status = 'completed'
)
SELECT
  f.cohort_month,
  activity.activity_month,
  COUNT(DISTINCT activity.user_id) AS retained_customers
FROM first_orders f
JOIN activity ON activity.user_id = f.user_id
GROUP BY f.cohort_month, activity.activity_month
ORDER BY f.cohort_month, activity.activity_month;
