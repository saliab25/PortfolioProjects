-- Separate fictional account mapping to test a whole-account change.
-- Team A and Team B are demonstration labels, not source-data owners.
WITH scoped_charges AS (
    SELECT SubAccountId, BilledCost
    FROM aws_raw
    WHERE BillingCurrency = 'USD'
      AND BillingPeriodStart::DATE = DATE '2024-09-01'
      AND BillingPeriodEnd::DATE = DATE '2024-10-01'
      AND ChargePeriodStart >= DATE '2024-09-01'
      AND ChargePeriodStart < DATE '2024-09-22'
),
scenarios (scenario) AS (VALUES ('before'), ('after')),
fictional_map (scenario, subaccount_id, team) AS (
    VALUES ('before', '11353890204', 'Demo Team A'),
           ('after',  '11353890204', 'Demo Team B')
),
attributed AS (
    SELECT
        scenarios.scenario,
        COALESCE(fictional_map.team, 'Unallocated') AS team,
        COUNT(*) AS charge_rows,
        SUM(BilledCost) AS net_billed_cost
    FROM scoped_charges
    CROSS JOIN scenarios
    LEFT JOIN fictional_map
      ON fictional_map.scenario = scenarios.scenario
     AND fictional_map.subaccount_id = scoped_charges.SubAccountId
    GROUP BY ALL
),
comparison AS (
    SELECT
        team,
        COALESCE(MAX(net_billed_cost) FILTER (WHERE scenario = 'before'), 0) AS before_cost,
        COALESCE(MAX(net_billed_cost) FILTER (WHERE scenario = 'after'), 0) AS after_cost,
        COALESCE(MAX(charge_rows) FILTER (WHERE scenario = 'before'), 0) AS before_rows,
        COALESCE(MAX(charge_rows) FILTER (WHERE scenario = 'after'), 0) AS after_rows
    FROM attributed
    GROUP BY team
),
raw_totals AS (
    SELECT
        COUNT(*) AS raw_rows,
        SUM(BilledCost) AS raw_net,
        SUM(BilledCost) FILTER (WHERE SubAccountId = '11353890204') AS moved_account_net
    FROM scoped_charges
),
totals AS (
    SELECT
        SUM(before_cost) AS before_net,
        SUM(after_cost) AS after_net,
        SUM(before_rows) AS before_rows,
        SUM(after_rows) AS after_rows,
        SUM(after_cost - before_cost) FILTER (WHERE team = 'Demo Team A') AS team_a_change,
        SUM(after_cost - before_cost) FILTER (WHERE team = 'Demo Team B') AS team_b_change,
        SUM(after_cost - before_cost) FILTER (WHERE team = 'Unallocated') AS unallocated_change
    FROM comparison
),
duplicate_keys AS (
    SELECT scenario, subaccount_id FROM fictional_map
    GROUP BY ALL HAVING COUNT(*) > 1
),
verified AS (
    SELECT
        raw_net,
        CASE WHEN NOT EXISTS (SELECT 1 FROM duplicate_keys)
                  AND before_rows = raw_rows AND after_rows = raw_rows
                  AND before_net = raw_net AND after_net = raw_net
                  AND team_a_change = -moved_account_net
                  AND team_b_change = moved_account_net
                  AND unallocated_change = 0
             THEN TRUE ELSE ERROR('Account transfer failed allocation integrity checks')
        END AS transfer_check_passed
    FROM totals CROSS JOIN raw_totals
)
SELECT team, before_cost, after_cost, after_cost - before_cost AS net_change,
       raw_net AS day_21_net_billed_cost, transfer_check_passed
FROM comparison CROSS JOIN verified
ORDER BY team;
