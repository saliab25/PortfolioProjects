# Power BI build guide | AWS cost review

This is a one-page report specification with [ready-to-import extracts](report/), not a PBIX file. The extracts contain aggregates only. Run `report.py` from the project folder to regenerate them.

## Set up the page

1. In Power BI Desktop, import each of the five CSV files from `report/` using **Get data → Text/CSV**. Use the filename without the extension as each table name. Use a US decimal point, Decimal Number for monetary columns, Whole Number for counts and Text for the subaccount ID and SKU. Values such as 0E-12 mean zero.
2. Keep the tables disconnected. Services are weekly, allocation is month-to-date and the forecast has one row. Joining them would repeat totals. Use a 16:9 canvas titled **AWS cost review • September 2024 • USD**. Label the comparison dates explicitly. Use two decimal places for USD and no display-unit abbreviation.
3. Add these measures to the corresponding tables. Sum before rounding.

```dax
Weekly change = SUM(services[dollar_change])
```

```dax
Showback total = SUM(allocation[net_billed_cost])
```

```dax
Tagged row share = DIVIDE(CALCULATE(SUM(allocation[charge_rows]), allocation[business_unit] <> "Unallocated"), CALCULATE(SUM(allocation[charge_rows]), REMOVEFILTERS(allocation)))
```

## Arrange the visuals

- **Top:** Cards for forecast[day_21_net], forecast[forecast_usd] and Weekly change. Use Max for the single-row fields. Expect $19,414.35, $27,734.79 and −$927.14.
- **Middle left:** Service table with Service, both weekly sums and Weekly change. Sort ascending by change. Label weeks Sep 8–14 and Sep 15–21. Highlight negative and positive values with distinct colors and retain minus signs.
- **Middle right:** Waterfall by ec2[ChargeCategory] and sum of ec2[SignedChange]. The total must be −$1,114.14. Beneath it show drivers[business_unit], SkuId and summed billed_change. Label the two rows g5.4xlarge (4GQW…) and c5.12xlarge (SEPZ…) in the caption. Verify $5,149.72 combined.
- **Lower left:** Showback table by allocation[business_unit] with Showback total. Keep Unallocated visible (−$30,483.71); the grand total must match day 21. Display Tagged row share as 64.6% beside the table. This is row coverage, not a percentage of net spend.
- **Lower right:** Label this block **After close only**. Show forecast[actual_usd], signed_error_usd and absolute_error_usd as cards: $31,144.93, −$3,410.14 and $3,410.14. Add the note “Finalized sample; not a live forecast.”

Disable interactions from the service table to the headline weekly card so selecting a service cannot silently change the overall figure. Keep the after-close block separate from the information used to make the original decision.
