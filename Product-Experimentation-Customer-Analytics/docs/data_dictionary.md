# Analytical data dictionary

| Source field | Analytical field | Role | Description |
|---|---|---|---|
| `segment` | `exposure` | Treatment | Randomized assignment: no email, men's email, or women's email |
| `conversion` | `conversion` | Outcome | 1 when the customer purchased during the outcome window |
| `visit` | `visit` | Outcome | 1 when the customer visited during the outcome window |
| `spend` | `spend` | Primary outcome | Customer spend during the outcome window, including zeros |
| `recency` | `recency` | Pre-treatment covariate | Months since last purchase, 1–12 |
| `history` | `history` | Pre-treatment covariate | Historical customer spend |
| `history_segment` | `history_segment` | Pre-treatment segment | Binned historical spend supplied by the source |
| `channel` | `channel` | Pre-treatment segment | Prior purchase channel |
| `zip_code` | `zip_code` | Pre-treatment segment | Rural, suburban, or urban geography; source typo normalized |
| `newbie` | `newbie` | Pre-treatment segment | New-customer indicator |
| `mens` | `mens` | Pre-treatment covariate | Historical men's-category purchase indicator |
| `womens` | `womens` | Pre-treatment covariate | Historical women's-category purchase indicator |

`customer_id` is generated from source row order for database traceability. It is
not an original durable customer identifier.
