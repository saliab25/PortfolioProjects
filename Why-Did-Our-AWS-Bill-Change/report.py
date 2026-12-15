"""Reconcile the local case study and export small Power BI inputs."""
import argparse
import csv
from decimal import Decimal
from pathlib import Path

import duckdb

parser = argparse.ArgumentParser()
parser.add_argument("--archive", default="focus_data_table.csv.gz")
args = parser.parse_args()
db = duckdb.connect("billing.duckdb", read_only=True)
db.execute("SET VARIABLE focus_archive = ?", [args.archive])


def query(name):
    result = db.sql(Path(name + ".sql").read_text(encoding="utf-8-sig"))
    return [dict(zip(result.columns, row)) for row in result.fetchall()]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def export(name, rows):
    with Path("report", name + ".csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


forecast, = query("forecast_day21")
with open("forecast_record.csv", encoding="utf-8") as f:
    saved, = csv.DictReader(f)
check(forecast["forecast_usd"] == Decimal(saved["forecast_usd"]), "Forecast record changed")
score, = query("forecast_score")
services = sorted(query("weekly"), key=lambda r: -abs(r["dollar_change"]))
ec2 = query("ec2_drilldown")
units = query("allocation_by_business_unit")
transfer = query("allocation_transfer_check")
drivers = query("ec2_usage_drivers")
tags = query("ec2_attribution")
check(all(r["transfer_check_passed"] for r in transfer), "Transfer failed")
check(all(r["reconciles_to_bill"] for r in units), "Allocation mismatch")
check(sum(r["net_billed_cost"] for r in units) == forecast["day_21_net"], "Day 21 mismatch")
check({r["SkuId"] for r in tags} == {r["SkuId"] for r in drivers[:2]}, "Review leading items")
for week, start, stop in [(1, 8, 15), (2, 15, 22)]:
    raw, = db.execute("""
        SELECT SUM(BilledCost) FROM aws_raw
        WHERE ChargePeriodStart >= make_date(2024,9,?)
          AND ChargePeriodStart < make_date(2024,9,?)""", [start, stop]).fetchone()
    key = f"week_{week}_billed_cost"
    check(sum(r[key] for r in services) == raw, "Service mismatch")
    service = next(r for r in services if r["Service"] == "Amazon Elastic Compute Cloud")
    check(sum(r[key] for r in ec2) == service[key], "EC2 mismatch")
    usage = next(r for r in ec2 if r["ChargeCategory"] == "Usage")
    check(sum(r[key] for r in drivers) == usage[key], "Usage mismatch")
    check(sum(r[f"week_{week}_cost"] for r in tags) == sum(r[key] for r in drivers[:2]), "Tag mismatch")
Path("report").mkdir(exist_ok=True)
export("services", services)
export("ec2", ec2)
export("drivers", tags)
export("allocation", [{k: r[k] for k in ("business_unit", "charge_rows", "net_billed_cost")} for r in units])
export("forecast", [{**forecast, **score}])
print("Checks passed:", len(services), "services,", len(units), "allocation groups.", score)
