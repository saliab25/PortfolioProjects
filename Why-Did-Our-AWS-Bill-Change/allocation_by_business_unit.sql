-- Day-21 retrospective: attribute each charge using the export's business_unit tag.
-- No inference from an account name, and no redistribution of untagged credits.
WITH charge_lines AS (
    SELECT
        NULLIF(TRIM(JSON_EXTRACT_STRING(TRY_CAST(Tags AS JSON), '$.business_unit')), '') AS unit_tag,
        CAST(BilledCost AS DECIMAL(38, 12)) AS billed_cost
    FROM read_csv(getvariable('focus_archive'),
                  header = true, all_varchar = true, nullstr = ['', 'NULL'])
    WHERE ProviderName = 'AWS'
      AND BillingCurrency = 'USD'
      AND BillingPeriodStart::DATE = DATE '2024-09-01'
      AND BillingPeriodEnd::DATE = DATE '2024-10-01'
      AND ChargePeriodStart::TIMESTAMP >= DATE '2024-09-01'
      AND ChargePeriodStart::TIMESTAMP < DATE '2024-09-22'
),
by_unit AS (
    SELECT
        unit_tag IS NULL AS is_unallocated,
        COALESCE(unit_tag, 'Unallocated') AS business_unit,
        COUNT(*) AS charge_rows,
        SUM(billed_cost) AS net_billed_cost,
        SUM(ABS(billed_cost)) AS absolute_billing_activity
    FROM charge_lines
    GROUP BY ALL
),
raw_totals AS (
    SELECT COUNT(*) AS raw_rows, SUM(BilledCost) AS raw_net
    FROM aws_raw
    WHERE BillingCurrency = 'USD'
      AND BillingPeriodStart::DATE = DATE '2024-09-01'
      AND BillingPeriodEnd::DATE = DATE '2024-10-01'
      AND ChargePeriodStart >= DATE '2024-09-01'
      AND ChargePeriodStart < DATE '2024-09-22'
)
SELECT
    by_unit.*,
    raw_net AS day_21_net_billed_cost,
    CASE WHEN SUM(charge_rows) OVER () = raw_rows
              AND SUM(net_billed_cost) OVER () = raw_net
         THEN TRUE ELSE ERROR('Business-unit allocation does not reconcile to the scoped bill')
    END AS reconciles_to_bill
FROM by_unit CROSS JOIN raw_totals
ORDER BY is_unallocated DESC, ABS(net_billed_cost) DESC, business_unit;
