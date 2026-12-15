-- Break down the EC2 Usage increase by comparable billed item.
-- Read the original export because the lightweight aws_raw table does not
-- retain charge descriptions, pricing quantities, or list rates.
WITH usage_lines AS (
    SELECT
        CASE WHEN ChargePeriodStart::TIMESTAMP < DATE '2024-09-15'
             THEN 1 ELSE 2 END AS week,
        SkuId,
        ChargeDescription,
        RegionId,
        PricingUnit,
        CAST(PricingQuantity AS DECIMAL(38, 12)) AS quantity,
        CAST(ListUnitPrice AS DECIMAL(38, 12)) AS list_rate,
        CAST(BilledCost AS DECIMAL(38, 12)) AS cost,
        SubAccountId
    FROM read_csv(getvariable('focus_archive'),
                  header = true, all_varchar = true, nullstr = ['', 'NULL'])
    WHERE ProviderName = 'AWS'
      AND BillingCurrency = 'USD'
      AND ServiceName = 'Amazon Elastic Compute Cloud'
      AND ChargeCategory = 'Usage'
      AND ChargePeriodStart::TIMESTAMP >= DATE '2024-09-08'
      AND ChargePeriodStart::TIMESTAMP <  DATE '2024-09-22'
),
weekly_costs AS (
    SELECT
        SkuId,
        ChargeDescription,
        RegionId,
        PricingUnit,
        COUNT(DISTINCT SubAccountId) AS account_count,
        COUNT(*) FILTER (WHERE SubAccountId IS NULL) AS missing_account_rows,
        CASE WHEN account_count = 1 AND missing_account_rows = 0
             THEN MAX(SubAccountId) END AS sole_subaccount_id,
        COALESCE(SUM(cost) FILTER (WHERE week = 1), 0) AS week_1_billed_cost,
        COALESCE(SUM(cost) FILTER (WHERE week = 2), 0) AS week_2_billed_cost,
        SUM(quantity) FILTER (WHERE week = 1) AS week_1_quantity,
        SUM(quantity) FILTER (WHERE week = 2) AS week_2_quantity,
        COUNT(*) FILTER (WHERE quantity IS NULL) AS missing_quantity_rows,
        MIN(list_rate) FILTER (WHERE week = 1) AS week_1_min_list_rate,
        MAX(list_rate) FILTER (WHERE week = 1) AS week_1_max_list_rate,
        MIN(list_rate) FILTER (WHERE week = 2) AS week_2_min_list_rate,
        MAX(list_rate) FILTER (WHERE week = 2) AS week_2_max_list_rate,
        COUNT(*) FILTER (WHERE list_rate IS NULL) AS missing_rate_rows
    FROM usage_lines
    GROUP BY SkuId, ChargeDescription, RegionId, PricingUnit
),
changes AS (
    SELECT *, week_2_billed_cost - week_1_billed_cost AS billed_change
    FROM weekly_costs
)
SELECT
    *,
    week_1_billed_cost / NULLIF(week_1_quantity, 0) AS week_1_billed_per_unit,
    week_2_billed_cost / NULLIF(week_2_quantity, 0) AS week_2_billed_per_unit,
    SUM(billed_change) OVER (PARTITION BY PricingUnit) AS change_for_pricing_unit,
    SUM(billed_change) OVER () AS total_ec2_usage_change
FROM changes
ORDER BY billed_change DESC, SkuId, ChargeDescription, RegionId, PricingUnit;
