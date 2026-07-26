# Source-data contract

Place the five CMS source files in `data/raw/` using these names:

```text
mcpac-snf_2019.csv
mcpac-snf_2020.csv
mcpac-snf_2021.csv
mcpac-snf_2022.csv
mcpac-snf_2023.csv
```

The pipeline requires `PRVDR_ID`, `STATE`, `SMRY_CTGRY`,
`TOT_MDCR_STDZD_PYMT_AMT`, and `BENE_DUAL_PCT`. Provider identifiers must be
unique within each year, payments must be nonnegative, and dual-eligible
percentages must be between 0 and 100 or use CMS's `*` suppression marker.

The raw CSVs remain outside Git because CMS can republish its public-use files.
The access date and exact file provenance should be recorded whenever the
analysis is refreshed.
