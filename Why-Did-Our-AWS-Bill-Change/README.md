# Why Did Our AWS Bill Change?

**Finance:** Keep the day-21 estimate at **$27,735** until Engineering confirms whether higher runtime will continue and Finance checks the remaining promotional credits. **Engineering:** Investigate additional EC2 hours tagged PeoriaData. The weekly bill fell because credits grew faster than usage charges.

[Decision memo](decision_memo.md) · [Power BI build guide](power_bi.md) · [Report data](report/) · [Forecast record](forecast_record.md)

I used DuckDB and Python to analyze 5,181,336 AWS rows in the FinOps Foundation's anonymized FOCUS 1.0 public sample. The export covers all 30 days of September 2024 in USD with no missing or invalid charge starts or billed amounts. I sum signed `BilledCost` to measure the bill. `EffectiveCost` spreads applicable commitment costs over the usage they cover, so it answers a different cost question. I never add the two.

## Weekly comparison

I compared September 8–14 with September 15–21 using signed `BilledCost`. The query returned 57 services, and the service totals reconciled to the raw billed total for each week. Overall spend fell **$927.14**.

| Finding | Service | Week 1 | Week 2 | Change |
| --- | --- | ---: | ---: | ---: |
| Largest increase | Amazon Relational Database Service (RDS) | $768.90 | $897.53 | +$128.63 |
| Largest movement and highest Week 2 spend | Amazon Elastic Compute Cloud (EC2) | $4,407.39 | $3,293.24 | −$1,114.14 |

Amounts are in USD. Changes are calculated before rounding.

## What drove the EC2 change?

EC2 usage charges rose **$12,203.01**, while additional AWS Open Source Promotional Credits reduced the bill by **$13,317.15**. That explains the **$1,114.14 net decrease**. I would not use the lower net bill as evidence of a lower ongoing usage run rate.

The two biggest usage increases were On-Demand Linux `g5.4xlarge` (**+$2,618.29**) and `c5.12xlarge` (**+$2,531.43**) in `us-east-1`. Both had more billed instance-hours at unchanged hourly rates and were billed to the same subaccount. Together they explain 42.2% of the EC2 usage increase. I'd ask the account's engineering owner to identify the workloads and confirm whether the extra runtime was expected and whether it will continue. The anonymized sample does not establish the operational cause.

## Cost allocation as of day 21

The export names the subaccount `Atlas Orion`. All charges behind the two EC2 usage increases carry the `business_unit` tag `PeoriaData`. Other charges in the same subaccount carry different tags or no tag, so I would use `PeoriaData` as a routing lead and ask the account owner to confirm the responsible engineering team.

I assign each charge to the business unit on that row. Missing or unreadable tags go to **Unallocated**. For September 1–21, tagged lines total **$49,898.06** and Unallocated is a net **−$30,483.71**, mainly because it includes untagged credits. The combined amount reconciles to **$19,414.35** across 3,295,393 AWS billing rows. I preserve the credits as recorded instead of assuming who should receive them.

In a separate fictional mapping test, I move the entire subaccount from Demo Team A to Demo Team B. Its day-21 net balance is **−$693.06**, so Team A's total rises by $693.06 and Team B's falls by the same amount. Unallocated and the bill total are unchanged. The test checks for duplicate mapping keys, unchanged row counts and totals, and equal-and-opposite changes. The demo teams are not owners from the source.

## Month-end estimate

I recorded a **$27,734.79** day-21 baseline before running the scoring query. I divided the signed billed cost for September 1–21 ($19,414.35) by 21 calendar days and multiplied the unrounded daily average by 30. See the [forecast record](forecast_record.md) and [saved input to scoring](forecast_record.csv).

September closed at **$31,144.93** in the sample. The signed error (estimate minus actual) was **−$3,410.14**, and the absolute error was **$3,410.14**. The baseline expected about $8,320 of net billed cost over the final nine days; the export shows about $11,731. Daily usage charges and daily credits both increased in those nine days, and the extra credits only partly offset the extra usage charges.

I'd give Finance the baseline as a starting point and check expected usage and remaining promotional credits separately before adjusting it. This is a retrospective backtest from one finalized export, not a true day-21 snapshot or evidence of future accuracy. Charge dates alone don't prove the rows were visible on day 21.

## Run locally

Download `focus_data_table.csv.gz` using **Download raw file** on the [Foundation's full archive page](https://github.com/FinOps-Open-Cost-and-Usage-Spec/FOCUS-Sample-Data/blob/main/FOCUS-1.0/focus_data_table.csv.gz). Place the archive in this directory, or use `--archive` to point to its location. The archive and local database are excluded from Git.

From this directory in Windows PowerShell, run:

```powershell
py -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
& ".\.venv\Scripts\python.exe" run.py coverage.sql
& ".\.venv\Scripts\python.exe" run.py weekly.sql
& ".\.venv\Scripts\python.exe" run.py ec2_drilldown.sql
& ".\.venv\Scripts\python.exe" run.py ec2_usage_drivers.sql
& ".\.venv\Scripts\python.exe" run.py ec2_attribution.sql
& ".\.venv\Scripts\python.exe" run.py allocation_by_business_unit.sql
& ".\.venv\Scripts\python.exe" run.py allocation_transfer_check.sql
& ".\.venv\Scripts\python.exe" run.py forecast_day21.sql
& ".\.venv\Scripts\python.exe" run.py forecast_score.sql
& ".\.venv\Scripts\python.exe" report.py
```

`coverage.sql` loads the AWS rows into `billing.duckdb` and checks the billing period, currency, charge-date coverage, and missing values. `weekly.sql` returns both weekly totals and the signed dollar change by service. `ec2_drilldown.sql` reconciles the EC2 change by charge category. `ec2_usage_drivers.sql` compares dollars, quantities, and rates by billed item. `ec2_attribution.sql` checks attribution for the two biggest EC2 usage drivers. `allocation_by_business_unit.sql` reconciles the tag-based breakdown, and `allocation_transfer_check.sql` runs the fictional mapping test. If the archive is outside the project folder, pass the same `--archive` path to the coverage, EC2 usage driver, EC2 attribution, and business-unit allocation queries.

`forecast_day21.sql` reproduces the baseline; it does not change the saved record. `forecast_score.sql` reads the saved estimate and checks that the actuals have full-month coverage and that their first 21 days match the recorded input.

`report.py` reruns the analytical checks and exports five aggregate CSVs. Use the same `--archive` argument here too. The checks compare raw weekly totals with all 57 services, EC2 with its categories, and usage charges with the billed items. They also verify the leading items, transfer test, day-21 allocation and saved estimate.
