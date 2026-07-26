"""Stable analysis constants that are fixed before estimating effects."""

CONTROL_ARM = "No E-Mail"
TREATMENT_ARMS = ("Mens E-Mail", "Womens E-Mail")
ALL_ARMS = (CONTROL_ARM, *TREATMENT_ARMS)
PRIMARY_METRIC = "spend"
GUARDRAIL_METRIC = "conversion"
SUPPORTING_METRIC = "visit"
ALPHA = 0.05
POWER = 0.80
SEED = 20260320
KAGGLE_HANDLE = "bofulee/kevin-hillstrom-minethatdata-e-mailanalytics"
