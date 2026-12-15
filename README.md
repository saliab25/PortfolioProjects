# Portfolio Projects

This repository contains my data analytics, experimentation, machine-learning,
SQL, and business-intelligence projects. The four projects below are my most
complete examples of reproducible analytical work.

## Flagship projects

### Why Did Our AWS Bill Change?

[AWS cost analysis](./Why-Did-Our-AWS-Bill-Change) · [Decision memo](./Why-Did-Our-AWS-Bill-Change/decision_memo.md)

I used SQL and Python to explain how a $12,203 increase in EC2 usage charges
could coincide with a lower bill. I reconciled costs by business unit and
backtested a day-21 forecast using anonymized FOCUS sample data.

### Fraud and Risk Decision System

[View the project](./Fraud-Risk-Decision-System)

I built a fraud-review decision system using synthetic PaySim mobile-money
transactions. I used PostgreSQL, Python, scikit-learn, LightGBM, probability
calibration, cost-sensitive threshold selection, and a daily investigation-
capacity constraint. The project includes a leakage audit, automated checks,
segment-level error analysis, SHAP explanations, monitoring, tests, GitHub
Actions, Docker, and a Streamlit interface.

On the held-out chronological test period, the policy reviewed 1,000 of 89,466
transactions and captured 79.87% of simulated fraud under a 200-review-per-day
limit. Because PaySim is synthetic and unusually separable, I present this as
evidence of the workflow—not evidence of production model performance.

### Product Experimentation and Customer Analytics

[View the project](./Product-Experimentation-Customer-Analytics)

I analyzed the randomized Hillstrom email experiment with DuckDB, Python, and
intent-to-treat estimation. I pre-specified the decision metrics, audited power
and randomization balance, applied multiplicity corrections, estimated
heterogeneous effects, and translated incremental spend into an explicit
economic threshold. The project includes tested SQL/Python pipelines, exact
dependency versions, GitHub Actions, Docker, a recommendation memo, and a
Streamlit decision dashboard.

The men's email increased mean spend by $0.77 per assigned customer versus no
email (95% CI $0.49 to $1.05). I recommend the global men's campaign when its
margin-adjusted value exceeds contact cost; I treat personalization results as
exploratory until a new experiment confirms them.

### Medicare Skilled Nursing Facility Payment Analysis

[View the project](./Medicare-SNF-Payment-Analysis)

I analyzed CMS public-use data from 2019–2023 using DuckDB SQL, pandas,
Matplotlib, and seaborn. The project includes an executable data contract,
raw/staging/mart layers, a command-line pipeline, exact version pins, automated
tests, GitHub Actions, a 2023 state comparison, a dual-eligible beneficiary
analysis, and a five-year balanced panel of 13,497 providers.

The results are descriptive. I explicitly discuss suppression, unweighted
provider means, survivorship selection in the balanced panel, and the limits of
causal interpretation.

## Additional projects

- **Nashville housing data cleaning (`Data Cleaning.sql`)** — I used SQL updates,
  parsing, standardization, duplicate checks, and schema changes to clean a
  housing dataset.
- **COVID-19 exploration (`The Covid Project.sql`)** — I used joins, subqueries,
  temporary tables, and views to explore cases, deaths, and vaccination data.
- **Bike-sales analysis (`Excel Project Dataset.xlsx`)** — I used Excel pivot
  tables and charts to analyze customer and sales patterns.
- **Data-professional survey (`Project - Data Professional Survey Breakdown.pbix`)**
  — I built a Power BI report with demographic, compensation, satisfaction, and
  tool-use views.
- **Smartphone behavioral analysis (`AB Testing.py`)** — This is an observational
  statistical comparison of screen time, app use, and demographics using Welch's
  t-test, ANOVA, chi-square analysis, correlation, and OLS. Despite the legacy
  filename, it is not a randomized A/B test and does not support causal claims.
- **Weather time-series analysis (`Time Series Analysis.py`)** — I analyzed 2024
  North Carolina precipitation and temperature using rolling summaries,
  decomposition, correlation, and visualization.
- **NYC drinking-water analysis (`NYC Water Quality Analysis.py`)** — I cleaned
  daily measurements, compared them with regulatory limits, and visualized
  potential violations and trends.
- **E-commerce SQL analysis (`ecom analysis.sql`)** — I calculated sales,
  category, discount, city, and payment-method summaries.
- **Danny's Diner SQL case study (`Danny's Diner SQL Case Study.sql`)** — I used
  joins, conditional logic, subqueries, and window functions to analyze spending,
  visits, menu preferences, membership timing, and loyalty points.
