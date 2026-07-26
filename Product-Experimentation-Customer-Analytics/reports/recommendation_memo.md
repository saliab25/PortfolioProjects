# Campaign recommendation memo

## Recommendation

I recommend the **men's email campaign for the full experiment-eligible audience** if the
expected contribution margin from $0.77 in incremental spend
per assignment exceeds the delivery and customer-contact cost. I would not deploy a
segment-specific campaign rule from this one experiment.

At 100,000 assignments, the point estimate implies approximately
**$76,983 in incremental gross spend** and
**681 incremental conversions** relative to
no email. These are gross outcomes, not profit.

## Evidence

- Men's email increased mean spend by **$0.77** per assigned
  customer (95% CI $0.49 to $1.05;
  Holm-adjusted p < 0.0001).
- Women's email increased mean spend by **$0.42**
  (95% CI $0.17 to $0.68).
- In the secondary head-to-head comparison, men's email exceeded women's email by
  **$0.35** in mean spend (95% CI
  $0.03 to $0.66).
- The largest absolute standardized baseline difference was 0.014, below
  the conventional 0.10 randomization diagnostic threshold.

## To whom

The confirmatory evidence supports one simple policy: send men's email to customers who
meet the experiment's original eligibility criteria. The dataset does not document those
eligibility rules, so I would not extrapolate to a broader population without a new test.

The pre-specified affinity analysis produced these point estimates:

- Both categories: Mens E-Mail has the largest observed incremental spend ($1.82), but I treat this as exploratory.
- Mens only: Mens E-Mail has the largest observed incremental spend ($0.68), but I treat this as exploratory.
- Womens only: Womens E-Mail has the largest observed incremental spend ($0.63), but I treat this as exploratory.

This is useful for forming follow-up hypotheses, not for claiming that the personalized
rule is proven. Segment tests are noisier, numerous, and evaluated in the same experiment.

## Operating threshold

Let `m` be gross margin as a proportion of spend and `c` be cost per email. The men's
campaign has positive expected contribution when:

```text
$0.7698 × m - c > 0
```

For example, at a 40% gross margin, the estimated break-even email cost is
$0.31 per assignment. This is a decision assumption,
not something contained in the Hillstrom file.

## Uncertainty and guardrails

The file records visits, conversions, and spend but not unsubscribes, complaints,
deliverability, promotional cost, or long-run fatigue. I would launch with monitoring for
those missing guardrails. I would also run a confirmatory personalization experiment
before using category affinity to select different messages.
