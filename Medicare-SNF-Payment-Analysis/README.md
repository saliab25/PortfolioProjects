# Medicare Skilled Nursing Facility Payment Analysis

I use CMS public-use data from 2019–2023 to study how Medicare Skilled Nursing
Facility (SNF) standardized payments vary across providers and states. I also
measure how average payments changed for facilities observed in all five years.

The analysis is descriptive. I do not interpret geographic or dual-eligibility
differences as causal effects.

## Results at a glance

- The 2023 file contains 14,161 provider-level records.
- The mean standardized payment was about $1.85 million, compared with a median
  of about $1.26 million. The gap shows that the distribution is right-skewed.
- New York had the highest jurisdiction-level provider mean in 2023, while
  Puerto Rico had the lowest among the reported jurisdictions.
- About 26% of provider records had a CMS-suppressed dual-eligible percentage.
  I exclude those records from the dual-eligible subgroup comparison rather
  than inventing values through imputation.
- The balanced panel contains 13,497 providers present in every year from 2019
  through 2023. Its mean payment increased from approximately $1.85 million to
  $1.88 million over the period, with substantial year-to-year variation.

![Top and bottom states by mean SNF standardized payment](state_comparison.png)

![Mean standardized payment for the balanced provider panel](trend_chart.png)

## Why I restructured the project

The original notebook documented the analysis and its results, but a notebook
alone makes it easy to execute cells out of order and difficult to test each
assumption automatically. I therefore keep the notebook as a readable results
walkthrough and place the reusable work in a Python package and command-line
pipeline.

This separation gives each artifact one job:

```text
CMS CSV files
    -> raw DuckDB tables
    -> data-contract checks
    -> typed staging tables
    -> provider and balanced-panel marts
    -> CSV results and charts
```

The pipeline stops before producing results if a required column is missing, a
provider identifier is duplicated within a year, a payment is invalid, or a
dual-eligible percentage falls outside its permitted range.

## Repository structure

```text
Medicare-SNF-Payment-Analysis/
├── data/
│   ├── README.md                 # Source schema and validation rules
│   └── raw/                      # Local CMS files; excluded from Git
├── scripts/
│   └── run_pipeline.py           # Reproducible command-line entry point
├── src/snf_analysis/
│   ├── contract.py               # Executable data contract
│   └── pipeline.py               # DuckDB layers, analysis, and charts
├── tests/                        # Unit and miniature end-to-end tests
├── mcpac-snf_analysis.ipynb      # Narrative results walkthrough
├── pyproject.toml                # Package and tool configuration
└── requirements.lock             # Exact dependency versions
```

## Data contract

The pipeline requires these source columns:

| Source column | Meaning | Validation used in this project |
|---|---|---|
| `PRVDR_ID` | CMS provider identifier | Present, nonblank, and unique among provider rows within a year |
| `STATE` | Provider jurisdiction | Present and nonblank |
| `SMRY_CTGRY` | Record aggregation level | At least one `PROVIDER` row must exist |
| `TOT_MDCR_STDZD_PYMT_AMT` | Total standardized Medicare payment | Numeric and nonnegative for provider rows |
| `BENE_DUAL_PCT` | Percentage of dual-eligible beneficiaries | 0–100, blank, or CMS suppression marker `*` |

CMS suppression is not treated as a software error. I preserve a suppression
indicator and convert the unavailable numeric percentage to null so it cannot
silently enter a numeric comparison.

## Reproduce the pipeline

Use Python 3.11 or 3.12. From this project directory:

```bash
python -m venv .venv
```

Activate the environment and install the locked dependencies:

```bash
python -m pip install -r requirements.lock
python -m pip install -e .
```

Download the 2019–2023 Medicare Post-Acute Care Utilization – Skilled Nursing
Facility files from CMS and place them under `data/raw/` using these names:

```text
mcpac-snf_2019.csv
mcpac-snf_2020.csv
mcpac-snf_2021.csv
mcpac-snf_2022.csv
mcpac-snf_2023.csv
```

Run the complete pipeline:

```bash
python scripts/run_pipeline.py --data-dir data/raw --output-dir output
```

To retain the intermediate DuckDB database for SQL inspection:

```bash
python scripts/run_pipeline.py \
  --data-dir data/raw \
  --output-dir output \
  --database-path output/snf_analysis.duckdb
```

## Run the reliability checks

The tests use small synthetic files, so they do not require the full CMS
download:

```bash
pytest
ruff check .
```

The tests cover missing columns, duplicate providers, suppression handling,
balanced-panel construction, output generation, and repository structure.
GitHub Actions runs the same checks whenever this project changes.

## Analytical choices

### Provider-level records

The source includes national, state, and provider summaries. I filter to
`SMRY_CTGRY = 'PROVIDER'` before calculating provider statistics. Mixing levels
would double-count information and make the mean uninterpretable.

### Unweighted means

Each provider receives the same weight. This answers a provider-level question,
not “What did the average beneficiary experience?” A beneficiary-level answer
would require weighting by an appropriate utilization count.

### Balanced panel

For the trend analysis, I retain only providers observed in all five years.
This prevents facilities entering and leaving the dataset from mechanically
changing the annual mean. The tradeoff is survivorship selection: the panel
does not represent facilities that opened, closed, or stopped reporting.

### Dual-eligible comparison

I compare reportable percentages above and below 50%. This threshold is a
descriptive segmentation rule, not a clinical or causal cutoff. Because CMS
suppression is not random, excluding suppressed records can bias the comparison.

## Limitations

- The public-use data and published results can change if CMS republishes files.
- The analysis does not control for case mix, facility size, policy changes, or
  pandemic-related effects.
- Standardized payments are not a direct measure of quality, profit, or value.
- State comparisons may reflect different provider composition.
- The balanced panel excludes provider entry and exit.
- The project does not identify causal effects.

## Data source

Centers for Medicare & Medicaid Services, Medicare Post-Acute Care & Hospice
public-use data, accessed February 2026. Raw source files are intentionally not
committed to this repository.
