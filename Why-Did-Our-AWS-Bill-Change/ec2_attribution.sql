-- Inspect the source tags on the two biggest EC2 Usage drivers.
SELECT
    SubAccountId,
    SubAccountName,
    SkuId,
    COALESCE(NULLIF(TRIM(JSON_EXTRACT_STRING(TRY_CAST(Tags AS JSON), '$.business_unit')), ''),
             'Unallocated') AS business_unit,
    COUNT(*) AS charge_rows,
    SUM(BilledCost::DECIMAL(38, 12)) FILTER (
        WHERE ChargePeriodStart::TIMESTAMP < DATE '2024-09-15') AS week_1_cost,
    SUM(BilledCost::DECIMAL(38, 12)) FILTER (
        WHERE ChargePeriodStart::TIMESTAMP >= DATE '2024-09-15') AS week_2_cost,
    COALESCE(week_2_cost, 0) - COALESCE(week_1_cost, 0) AS billed_change
FROM read_csv(getvariable('focus_archive'),
              header = true, all_varchar = true, nullstr = ['', 'NULL'])
WHERE ProviderName = 'AWS'
  AND BillingCurrency = 'USD'
  AND BillingPeriodStart::DATE = DATE '2024-09-01'
  AND BillingPeriodEnd::DATE = DATE '2024-10-01'
  AND ServiceName = 'Amazon Elastic Compute Cloud'
  AND ChargeCategory = 'Usage'
  AND ChargePeriodStart::TIMESTAMP >= DATE '2024-09-08'
  AND ChargePeriodStart::TIMESTAMP < DATE '2024-09-22'
  AND SkuId IN ('4GQWNPC9K2PZAY97', 'SEPZUZKD53RX92J8')
GROUP BY ALL
ORDER BY billed_change DESC;
