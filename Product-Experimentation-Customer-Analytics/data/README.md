# Hillstrom experiment data

Run `python scripts/download_data.py` from the project root. The script downloads
the selected Kaggle dataset and copies its only CSV to:

```text
data/raw/hillstrom.csv
```

The raw file is excluded from Git. The committed run manifest records the file's
SHA-256 checksum so a later analyst can verify whether they reproduced the same
analysis input.

This project expects 12 fields: recency, prior-spend segment, prior spend,
historical men's and women's category indicators, geography, new-customer flag,
prior channel, randomized treatment assignment, visit, conversion, and spend.

Exact duplicate rows are reported but not removed. The source has no customer
identifier, so two equal rows can represent different randomized customers with
the same observed characteristics and outcome.
