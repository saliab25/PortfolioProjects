# Experiment design specification

## Status and honesty about timing

This is a retrospective portfolio reconstruction of the plan I would lock
before analyzing a new experiment. It is not a preregistration: the Hillstrom
experiment is historical and its outcomes are already available. I keep this
document separate from the results so the estimand and decision rules are still
explicit and reviewable.

## Experimental unit and population

- Unit: one customer row.
- Arms: no email, men's email, and women's email.
- Assignment: treated as randomized based on the dataset documentation and
  checked with pre-treatment covariate-balance diagnostics.
- Estimand: intent-to-treat effect of assignment, not the effect among customers
  who opened, clicked, or complied. Those post-assignment variables are absent.
- Target population: customers who met the original experiment's eligibility
  criteria. The file does not document those criteria, so external validity is
  limited.

## Metrics

### Primary metric

Average spend per randomized customer. I use all assigned customers, including
the many customers with zero spend. Conditioning on conversion would break
randomization and answer a different question.

### Business guardrail

Conversion rate. I require that a spend recommendation not hide a materially
negative conversion effect. This is only a business-outcome guardrail. The file
does not contain unsubscribe, complaint, deliverability, or fatigue metrics, so
a real launch requires those additional safety measures.

### Supporting metric

Visit rate. This helps explain the funnel but does not replace the primary
decision metric.

## Hypotheses and estimators

For each active campaign, the null hypothesis is that assignment produces no
difference from no email. The alternative is two-sided because a campaign could
help or harm.

- Spend: difference in arithmetic means, Welch's t-test, and a 95% confidence
  interval. The outcome is zero-inflated and skewed, but randomization plus more
  than 21,000 observations per arm makes the mean the policy-relevant estimand
  and supports large-sample inference.
- Conversion and visit: difference in proportions, two-sample z-test, and
  Newcombe confidence interval.
- Relative effects are supporting context; decisions use absolute effects.

## Error control

- Familywise alpha: 0.05.
- The two active-versus-control comparisons are adjusted with Holm's procedure
  within each metric family.
- The men's-versus-women's comparison is secondary and labeled as such.
- Heterogeneous effects are exploratory. Holm adjustment is applied within each
  pre-specified segmentation family, but adjustment does not eliminate the need
  for independent confirmation.

## Power and minimum detectable effect

The fixed assignment produced approximately 21,300 customers per arm. Using
alpha 0.025 per active-control contrast for conservative planning and 80% power,
the retrospective design audit estimates an MDE of about:

- $0.35 in average spend per assigned customer.
- 0.25 percentage points in conversion rate at the observed 0.57% control rate.

These calculations use the observed control variance and therefore describe the
design after the fact; they are not evidence that the original investigators
planned around these exact values.

## Stopping rule

Analyze the complete fixed sample of 64,000 assignments once. Do not repeatedly
peek at p-values or stop when a favorable result appears. A future live test
should set its sample size and calendar duration before launch and cover at least
one complete business cycle.

## Pre-specified heterogeneity

I inspect prior category affinity, prior purchase channel, recency band, and
new-customer status. Every variable is measured before assignment. I do not
segment on visit, conversion, or spend because those are post-treatment outcomes.

The heterogeneous-effect analysis is hypothesis-generating. A personalized
campaign rule should be validated in a new randomized experiment.

## Decision rule

Recommend an active campaign only when:

1. Its primary spend effect is positive after multiplicity adjustment.
2. The confidence interval is operationally meaningful.
3. The conversion guardrail is not materially harmed.
4. Expected contribution is positive: incremental spend × gross margin exceeds
   send and contact cost.
5. Missing safety guardrails are collected during rollout.
