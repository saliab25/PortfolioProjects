-- Run once to load the AWS columns locally. Check every currency and period.
CREATE OR REPLACE TABLE aws_raw AS
SELECT BillingPeriodStart, BillingPeriodEnd, BillingCurrency,
       TRY_CAST(ChargePeriodStart AS TIMESTAMP) AS ChargePeriodStart,
       TRY_CAST(ChargePeriodEnd AS TIMESTAMP) AS ChargePeriodEnd,
       NULLIF(trim(ServiceName), '') AS ServiceName,
       ChargeCategory, ChargeClass, SubAccountId, SkuId,
       TRY_CAST(BilledCost AS DECIMAL(38, 12)) AS BilledCost
FROM read_csv(getvariable('focus_archive'),
              header = true, all_varchar = true, nullstr = ['', 'NULL'])
WHERE ProviderName = 'AWS';

SELECT BillingPeriodStart, BillingPeriodEnd, BillingCurrency,
       count(*) AS row_count,
       min(ChargePeriodStart::DATE) AS first_day,
       max(ChargePeriodStart::DATE) AS last_day,
       count(DISTINCT ChargePeriodStart::DATE) FILTER (
           WHERE ChargePeriodStart >= DATE '2024-09-01'
             AND ChargePeriodStart < DATE '2024-10-01'
       ) AS september_days,
       count(*) - count(ChargePeriodStart) AS missing_or_invalid_start,
       count(*) - count(BilledCost) AS missing_or_invalid_cost,
       count(*) - count(ServiceName) AS missing_service,
       count(*) - count(ChargeCategory) AS missing_category
FROM aws_raw
GROUP BY BillingPeriodStart, BillingPeriodEnd, BillingCurrency;
