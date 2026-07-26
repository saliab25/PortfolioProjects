# Product Experimentation and Customer Analytics

I analyze the randomized Hillstrom email experiment to answer a practical
decision question:

> Which campaign should I send, to whom, and under what economic assumptions?

The important word is **randomized**. Random assignment makes the
active-versus-control comparisons causal intent-to-treat estimates. I keep the
causal experiment separate from descriptive customer profiling and label all
segment-level personalization results as exploratory.

## Recommendation

I recommend the **men's email campaign for customers who meet the original
experiment's eligibility criteria**, provided its expected contribution exceeds
the cost of sending and customer contact.

- Incremental spend versus no email: **$0.77 per assigned customer**
  (95% CI $0.49 to $1.05).
- Incremental conversion: **0.68 percentage points**
  (95% CI 0.50 to 0.86 percentage points).
- At 100,000 assignments, the point estimate corresponds to approximately
  **$76,983 in incremental gross spend** and **681 incremental conversions**.
- Men's email also exceeded women's email by $0.35 in mean spend in a secondary
  comparison (95% CI $0.03 to $0.66).

These are gross outcomes, not profit. If gross margin is `m` and email/contact
cost is `c`, the estimated men's-email contribution per assignment is:

```text
$0.7698 × m - c
```

At a 40% gross margin, the point-estimate break-even cost is about $0.31 per
assignment.

![Outcomes by randomized arm](reports/figures/arm_outcomes.png)

![Intent-to-treat effect estimates](reports/figures/itt_effects.png)

## Why this is an experiment rather than an observational comparison

The `segment` field records assignment to no email, men's email, or women's
email. I analyze customers according to that assignment, including customers who
never visited or converted. This is intent-to-treat analysis.

I do not filter to visitors, clickers, or buyers. Those behaviors occur after
assignment; conditioning on them would break the randomized comparison.

The largest observed absolute standardized difference across the checked
pre-treatment covariates is 0.014, well below the common 0.10 diagnostic
threshold. Balance does not prove randomization, but it is consistent with it.

![Randomization balance diagnostics](reports/figures/randomization_balance.png)

## Data

I use the Kevin Hillstrom MineThatData email analytics dataset distributed through
[Kaggle](https://www.kaggle.com/datasets/bofulee/kevin-hillstrom-minethatdata-e-mailanalytics).
It contains 64,000 rows:

| Assignment | Customers |
|---|---:|
| No email | 21,306 |
| Men's email | 21,307 |
| Women's email | 21,387 |

The raw CSV is not committed. `data/source_metadata.json` records the Kaggle
dataset version and SHA-256 checksum used for the published results.

## Pre-analysis specification

Because this is a historical public experiment, I cannot honestly claim that I
preregistered its analysis. Instead, I include a
[retrospective design specification](docs/pre_analysis_plan.md) showing the plan
I would lock before a new experiment:

- Primary metric: mean spend per randomized customer.
- Business guardrail: conversion rate.
- Supporting metric: visit rate.
- Two-sided tests with familywise alpha 0.05.
- Holm adjustment for the two active-versus-control comparisons.
- 80% power design audit and minimum detectable effects.
- One fixed-sample analysis with no optional stopping.
- Pre-treatment segment analyses labeled exploratory.

The observed arm sizes could detect approximately $0.35 in mean spend and 0.25
percentage points in conversion at 80% power under the documented planning
assumptions.

## Statistical methods

### Spend

I estimate the arithmetic mean difference with a Welch confidence interval and
Welch t-test. Spend is zero-inflated and right-skewed, but average spend across
all assignments is the business estimand. Each arm has more than 21,000
customers, so large-sample inference for the mean is appropriate.

### Conversion and visits

I estimate absolute differences in proportions, use a two-sample proportion
test, and report Newcombe confidence intervals. Absolute percentage-point changes
are more actionable than relative lift alone.

### Heterogeneous effects

I pre-specify prior category affinity, prior channel, recency band, and
new-customer status. Holm adjustment is applied within each segment family.
These analyses are still exploratory because there are many estimates and no
independent validation experiment.

The point estimates suggest men's email for customers with men's-only or both-
category history and women's email for customers with women's-only history. I do
not recommend deploying that personalized rule yet; the simpler men's-email
policy has stronger global evidence.

![Exploratory affinity effects](reports/figures/segment_effects.png)

## DuckDB data layers

The SQL layer is checked into `sql/01_build_layers.sql`:

```text
raw.hillstrom
    -> staging.experiment
        -> mart.customer_cohort
```

- Raw preserves the source fields and adds a traceable row number.
- Staging applies types, normalizes the source's “Surburban” label, and creates
  pre-treatment affinity and recency segments.
- Mart exposes the analytical cohort with assignment, outcomes, prior spend,
  channel, recency, and customer segments.

DuckDB is deliberate here: a local immutable experimental extract does not need
the operational complexity of a PostgreSQL server.

## Repository structure

```text
Product-Experimentation-Customer-Analytics/
├── app/streamlit_app.py             # Economic decision dashboard
├── data/                             # Contract and source metadata; raw CSV ignored
├── docs/                             # Design plan, dictionary, and reasoning
├── reports/
│   ├── figures/                      # Generated charts
│   ├── metrics/                      # Effect estimates and diagnostics
│   ├── experiment_card.md
│   └── recommendation_memo.md
├── scripts/
│   ├── download_data.py
│   └── run_analysis.py
├── sql/01_build_layers.sql
├── src/experiment_analytics/        # Tested reusable analysis package
├── tests/
├── Dockerfile
├── pyproject.toml
└── requirements.lock
```

## Reproduce the project

Use Python 3.11 or 3.12:

```bash
python -m venv .venv
python -m pip install -r requirements.lock
python -m pip install -e .
python scripts/download_data.py
python scripts/run_analysis.py
```

Run the reliability checks without downloading the full dataset:

```bash
pytest
ruff check .
```

Launch the decision dashboard:

```bash
streamlit run app/streamlit_app.py
```

Or use Docker after generating the committed reports:

```bash
docker compose up --build
```

## Limitations

- The dataset does not document the experiment's eligibility rule or outcome
  window, limiting external validity.
- Spend is gross revenue, not profit.
- No unsubscribe, complaint, deliverability, or fatigue outcome is available.
- The file has no durable customer identifier. I report exact matching profiles
  but do not delete them as “duplicates.”
- Segment findings need confirmation in a new experiment.
- I do not use CUPED because the file lacks a clearly matching pre-period version
  of the primary outcome and the gain would not justify a weak assumption.
