"""Run a SQL file against the local project database."""
import argparse
from pathlib import Path

import duckdb

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("sql_file", type=Path)
parser.add_argument("--archive", default="focus_data_table.csv.gz")
args = parser.parse_args()

query = args.sql_file.read_text(encoding="utf-8-sig")
with duckdb.connect("billing.duckdb") as db:
    db.execute("SET VARIABLE focus_archive = ?", [args.archive])
    result = db.sql(query)
    if result is not None:
        rows = result.fetchmany(201)
        if len(rows) == 1:
            for name, value in zip(result.columns, rows[0]):
                print(f"{name:26} {value}")
        else:
            table = [result.columns] + [list(map(str, row)) for row in rows[:200]]
            widths = [max(map(len, column)) for column in zip(*table)]
            for line in table:
                print(" | ".join(cell.ljust(width) for cell, width in zip(line, widths)))
            if len(rows) > 200:
                print("Showing the first 200 rows.")
