# Day-21 forecast record

Recorded locally on December 15, 2026. This is a retrospective baseline for the September 2024 billing period using the finalized anonymized AWS export. It is not a forecast issued in September 2024. The full export was already available for coverage and attribution work, so this is not a blinded dataset. For this step I calculated and saved the estimate before running the scoring query; the forecast query uses no rows whose charge start falls after September 21.

- Target: total signed AWS `BilledCost` in USD for the September billing period. The goal is to estimate the bill, including recorded credits and other signed charges.
- Method: take the sum of signed billed cost for September 1–21, divide by 21 calendar days, and multiply by 30. Equivalently, add nine days at that same average to the observed amount. Use the unrounded average and round the final estimate to cents.
- Day-21 input: $19,414.352623233300 across 21 charge dates, about $924.49 per day.
- **Recorded estimate: $27,734.79.** This assumes days 22–30 average the same net cost per day as days 1–21. It does not model when credits will post or whether they will continue.
- Scoring rule: signed error = recorded estimate minus actual; absolute dollar error = magnitude of signed error. Keep this record fixed when scoring.
