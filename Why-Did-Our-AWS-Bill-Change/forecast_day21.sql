-- Baseline recorded before running the month-end scoring query.
-- Forecast the September invoice's signed BilledCost, not gross usage.
WITH observed AS (
    SELECT
        COUNT(DISTINCT ChargePeriodStart::DATE) AS days_seen,
        COUNT(*) FILTER (WHERE BilledCost IS NULL) AS missing_amounts,
        SUM(BilledCost) AS day_21_net
    FROM aws_raw
    WHERE BillingCurrency = 'USD'
      AND BillingPeriodStart::DATE = DATE '2024-09-01'
      AND BillingPeriodEnd::DATE = DATE '2024-10-01'
      AND ChargePeriodStart >= DATE '2024-09-01'
      AND ChargePeriodStart < DATE '2024-09-22'
)
SELECT
    days_seen,
    30 AS days_in_month,
    day_21_net,
    day_21_net / 21 AS average_net_per_day,
    CASE WHEN days_seen = 21 AND missing_amounts = 0
         THEN CAST(ROUND(day_21_net * 30 / 21, 2) AS DECIMAL(18, 2))
         ELSE ERROR('Forecast needs all 21 observed dates and non-null billed costs')
    END AS forecast_usd
FROM observed;
