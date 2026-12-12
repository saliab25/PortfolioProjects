# Why Did Our AWS Bill Change?

It's the end of day 21 of the billing month. Finance wants a month-end estimate, and engineering has time to investigate one cost change. What should I tell each team?

This is a FinOps portfolio case study in progress. I use local DuckDB and the FinOps Foundation's anonymized FOCUS 1.0 public sample. The analysis covers AWS billed costs for September 2024 in USD. The coverage check verified 5,181,336 AWS rows, all 30 dates in September, and zero missing or invalid charge starts or billed amounts. The weekly comparison, forecast, and Power BI report are still in progress.

## Run locally

Download `focus_data_table.csv.gz` using **Download raw file** on the [Foundation's full archive page](https://github.com/FinOps-Open-Cost-and-Usage-Spec/FOCUS-Sample-Data/blob/main/FOCUS-1.0/focus_data_table.csv.gz). Place the archive in this directory, or use `--archive` to point to its location. The archive and local database are excluded from Git.

From this directory in Windows PowerShell, run:

```powershell
py -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
& ".\.venv\Scripts\python.exe" run.py coverage.sql
& ".\.venv\Scripts\python.exe" run.py weekly.sql
```

`coverage.sql` loads the AWS rows into `billing.duckdb` and checks the billing period, currency, charge-date coverage, and missing values. The current `weekly.sql` previews five billing records. The next step is a service-level comparison of September 8–14 and September 15–21 using signed `BilledCost`.
