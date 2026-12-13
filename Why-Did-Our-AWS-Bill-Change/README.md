# Why Did Our AWS Bill Change?

It's the end of day 21 of the billing month. Finance wants a month-end estimate, and engineering has time to investigate one cost change. What should I tell each team?

This is a FinOps portfolio case study in progress. I use local DuckDB and the FinOps Foundation's anonymized FOCUS 1.0 public sample. The analysis covers AWS billed costs for September 2024 in USD. The coverage check verified 5,181,336 AWS rows, all 30 dates in September, and zero missing or invalid charge starts or billed amounts.

## Weekly comparison

I compared September 8–14 with September 15–21 using signed `BilledCost`. The query returned 57 services, and the service totals reconciled to the raw billed total for each week. Overall spend fell **$927.14**.

| Finding | Service | Week 1 | Week 2 | Change |
| --- | --- | ---: | ---: | ---: |
| Largest increase | Amazon Relational Database Service (RDS) | $768.90 | $897.53 | +$128.63 |
| Largest movement and highest Week 2 spend | Amazon Elastic Compute Cloud (EC2) | $4,407.39 | $3,293.24 | −$1,114.14 |

Amounts are in USD. Changes are calculated before rounding.

I'd start with EC2 to explain the overall decrease. My next step is to break down the change by charge category and account so engineering can verify the cause. The month-end estimate and final reporting are still ahead.

## Run locally

Download `focus_data_table.csv.gz` using **Download raw file** on the [Foundation's full archive page](https://github.com/FinOps-Open-Cost-and-Usage-Spec/FOCUS-Sample-Data/blob/main/FOCUS-1.0/focus_data_table.csv.gz). Place the archive in this directory, or use `--archive` to point to its location. The archive and local database are excluded from Git.

From this directory in Windows PowerShell, run:

```powershell
py -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
& ".\.venv\Scripts\python.exe" run.py coverage.sql
& ".\.venv\Scripts\python.exe" run.py weekly.sql
```

`coverage.sql` loads the AWS rows into `billing.duckdb` and checks the billing period, currency, charge-date coverage, and missing values. `weekly.sql` returns both weekly totals and the signed dollar change by service.
