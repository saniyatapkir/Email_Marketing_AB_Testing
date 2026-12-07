-- Experiment group performance
SELECT
    segment AS experiment_group,
    COUNT(*) AS total_customers,
    SUM(visit) AS total_visits,
    SUM(conversion) AS total_conversions,
    ROUND(AVG(visit) * 100, 2) AS visit_rate_percent,
    ROUND(AVG(conversion) * 100, 2) AS conversion_rate_percent,
    ROUND(SUM(spend), 2) AS total_revenue,
    ROUND(AVG(spend), 2) AS revenue_per_customer
FROM hillstrom_customers
GROUP BY segment
ORDER BY segment;

-- Campaign performance compared with control
WITH group_metrics AS (
    SELECT
        segment,
        AVG(visit) * 100 AS visit_rate,
        AVG(conversion) * 100 AS conversion_rate,
        AVG(spend) AS revenue_per_customer
    FROM hillstrom_customers
    GROUP BY segment
),
control AS (
    SELECT *
    FROM group_metrics
    WHERE segment = 'No E-Mail'
)
SELECT
    campaign.segment AS campaign_group,

    ROUND(campaign.visit_rate - control.visit_rate, 2)
        AS visit_rate_lift_pp,

    ROUND(campaign.conversion_rate - control.conversion_rate, 2)
        AS conversion_rate_lift_pp,

    ROUND(
        campaign.revenue_per_customer
        - control.revenue_per_customer, 2
    ) AS revenue_lift_per_customer

FROM group_metrics AS campaign
CROSS JOIN control
WHERE campaign.segment != 'No E-Mail'
ORDER BY campaign.segment;

-- Customer segment analysis
SELECT
    segment AS experiment_group,
    newbie AS customer_type,
    COUNT(*) AS total_customers,
    ROUND(AVG(visit) * 100, 2) AS visit_rate_percent,
    ROUND(AVG(conversion) * 100, 2) AS conversion_rate_percent,
    ROUND(AVG(spend), 2) AS revenue_per_customer
FROM hillstrom_customers
GROUP BY segment, newbie
ORDER BY segment, newbie;
