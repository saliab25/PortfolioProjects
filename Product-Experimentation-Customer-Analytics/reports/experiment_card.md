# Experiment card

## Purpose

Estimate the intent-to-treat effects of men's and women's email assignments on
spend, conversion, and visits, then convert the estimates into an operating
campaign policy.

## Design

- Three randomized assignment groups.
- 64,000 customer rows.
- Fixed-sample analysis.
- Primary metric: spend per assigned customer.
- Multiplicity: Holm adjustment for the two active-versus-control contrasts.

## Decision

Men's email is the preferred global campaign. The estimated incremental spend is
$0.77 per assigned customer versus no email, with a 95% confidence interval of
$0.49 to $1.05. The campaign is economically attractive only when incremental
spend multiplied by gross margin exceeds assignment cost.

## Intended use

- Portfolio demonstration of randomized experimentation and customer analytics.
- Illustration of causal intent-to-treat estimates and explicit economic policy.
- Input to a follow-up personalization experiment.

## Not intended for

- Deployment to an undocumented population.
- Estimating email profit without margin and campaign-cost inputs.
- Claiming that category-level personalization is confirmed.
- Measuring unsubscribe, complaint, deliverability, or long-term fatigue effects.

## Data limitations

The file has no durable customer identifier, eligibility definition, email cost,
gross margin, or true customer-safety guardrails. Exact matching rows are retained
because they cannot be identified as duplicate customers.
