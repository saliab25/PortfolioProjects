-- Evaluate the saved forecast without recalculating it.
-- Run from the project directory so the forecast record is available.
WITH saved_forecast AS (
    SELECT
        CAST(billing_period_start AS DATE) AS period_start,
        CAST(billing_period_end_exclusive AS DATE) AS period_end,
        CAST(observed_through AS DATE) AS observed_through,
        currency,
        CAST(observed_billed_cost AS DECIMAL(38, 12)) AS observed_billed_cost,
        CAST(forecast_usd AS DECIMAL(18, 2)) AS forecast_usd
    FROM read_csv('forecast_record.csv', header = true, all_varchar = true)
    WHERE method = 'daily_net_run_rate_v1'
),
month_totals AS (
    SELECT
        COUNT(DISTINCT ChargePeriodStart::DATE) AS days_seen,
        COUNT(*) FILTER (
            WHERE BilledCost IS NULL OR ChargePeriodStart IS NULL
               OR ChargePeriodStart < period_start OR ChargePeriodStart >= period_end
        ) AS invalid_rows,
        SUM(BilledCost) FILTER (
            WHERE ChargePeriodStart < observed_through + 1
        ) AS actual_first_21,
        SUM(BilledCost) FILTER (
            WHERE ChargePeriodStart >= observed_through + 1
        ) AS actual_last_9,
        SUM(BilledCost) AS actual_total
    FROM aws_raw JOIN saved_forecast
      ON BillingCurrency = currency
     AND BillingPeriodStart::DATE = period_start
     AND BillingPeriodEnd::DATE = period_end
),
scored AS (
    SELECT
        forecast_usd,
        CASE WHEN days_seen = DATE_DIFF('day', period_start, period_end)
                  AND invalid_rows = 0
                  AND actual_first_21 = observed_billed_cost
             THEN CAST(ROUND(actual_total, 2) AS DECIMAL(18, 2))
             ELSE ERROR('Actuals failed month coverage or do not match the forecast input')
        END AS actual_usd,
        CAST(ROUND(forecast_usd - observed_billed_cost, 2) AS DECIMAL(18, 2)) AS implied_last_9_usd,
        CAST(ROUND(actual_last_9, 2) AS DECIMAL(18, 2)) AS actual_last_9_usd
    FROM saved_forecast CROSS JOIN month_totals
)
SELECT
    *,
    forecast_usd - actual_usd AS signed_error_usd,
    ABS(forecast_usd - actual_usd) AS absolute_error_usd
FROM scored;
