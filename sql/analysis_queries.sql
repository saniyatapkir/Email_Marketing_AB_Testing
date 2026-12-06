-- 2. Churn rate by acquisition channel

SELECT
    acquisition_channel,
    COUNT(*) AS total_customers,
    SUM(CASE WHEN churned = 'yes' THEN 1 ELSE 0 END)
        AS churned_customers,
    ROUND(
        SUM(CASE WHEN churned = 'yes' THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*),
        2
    ) AS churn_rate_percentage
FROM subscriptions
GROUP BY acquisition_channel
ORDER BY churn_rate_percentage DESC;