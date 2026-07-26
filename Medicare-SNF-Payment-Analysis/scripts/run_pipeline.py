"""Command-line entry point for the Medicare SNF pipeline."""

from __future__ import annotations

import argparse
import json

from snf_analysis.pipeline import run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="data/raw")
    parser.add_argument("--output-dir", default="output")
    parser.add_argument("--database-path", default=":memory:")
    arguments = parser.parse_args()
    print(
        json.dumps(
            run_pipeline(arguments.data_dir, arguments.output_dir, arguments.database_path),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
