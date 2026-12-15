WITH ec2_weekly AS (
    SELECT
        ChargeCategory,
        ChargeClass,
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
    WHERE ServiceName = 'Amazon Elastic Compute Cloud'
      AND ChargePeriodStart >= DATE '2024-09-08'
      AND ChargePeriodStart <  DATE '2024-09-22'
    GROUP BY ChargeCategory, ChargeClass
)
SELECT
    ChargeCategory,
    ChargeClass,
    week_1_billed_cost,
    week_2_billed_cost,
    week_2_billed_cost - week_1_billed_cost AS SignedChange
FROM ec2_weekly
ORDER BY ABS(SignedChange) DESC, ChargeCategory, ChargeClass;
