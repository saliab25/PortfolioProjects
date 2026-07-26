"""Command-line entry point for the complete experiment analysis."""

from __future__ import annotations

import argparse
import json

from experiment_analytics.pipeline import run_analysis


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="data/raw/hillstrom.csv")
    parser.add_argument("--output-dir", default="reports")
    parser.add_argument("--database-path", default="artifacts/experiment.duckdb")
    arguments = parser.parse_args()
    print(
        json.dumps(
            run_analysis(arguments.source, arguments.output_dir, arguments.database_path),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
