-- September 2024 AWS billing, USD. Weeks are September 8-14 and 15-21.
WITH weekly_costs AS (
    SELECT
        ServiceName AS Service,
        SUM(BilledCost) AS total_billed_cost,
        SUM(
            CASE
                WHEN ChargePeriodStart < DATE '2024-09-15' THEN BilledCost
                ELSE 0
            END
        ) AS week_1_billed_cost,
        SUM(
            CASE
                WHEN ChargePeriodStart >= DATE '2024-09-15' THEN BilledCost
                ELSE 0
            END
        ) AS week_2_billed_cost
    FROM aws_raw
    WHERE ChargePeriodStart >= DATE '2024-09-08'
      AND ChargePeriodStart < DATE '2024-09-22'
    GROUP BY Service
)
SELECT
    Service,
    week_1_billed_cost,
    week_2_billed_cost,
    week_2_billed_cost - week_1_billed_cost AS dollar_change
FROM weekly_costs;
