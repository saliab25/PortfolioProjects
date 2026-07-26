# Design decisions and reasoning

## I use DuckDB instead of PostgreSQL

This project analyzes one immutable experimental extract. DuckDB keeps the SQL
layers executable without requiring a server, credentials, or a long-running
database. PostgreSQL would be reasonable in a production platform, but it would
add operational weight without improving this portfolio estimand.

## I estimate intent-to-treat effects

Randomization applies to assignment. I therefore compare everyone assigned to
each arm, including customers who did not visit or convert. Restricting the
analysis to visitors or converters would condition on outcomes affected by the
treatment and destroy the clean randomized comparison.

## I use spend per assigned customer as the primary metric

The decision is whether sending a campaign creates additional customer value.
Average spend over all assigned customers maps directly to incremental gross
revenue. Conversion is important, but it ignores order value.

## I report means despite a skewed outcome

Spend is mostly zero and has a long right tail. The arithmetic mean is still the
correct estimand for expected revenue. With roughly 21,000 independent customers
per arm, large-sample mean inference is useful. I retain confidence intervals and
do not present the p-value alone.

## I do not call duplicate profiles duplicate customers

The source has no customer identifier. Thousands of rows match on every supplied
field, but identical observed profiles can be distinct randomized customers.
Removing them would be an unsupported change to the experiment. I report their
count as a limitation and preserve all assignments.

## I keep personalization exploratory

The business question invites a “which message to whom” answer. Segment estimates
can easily turn noise into a complicated targeting rule. I pre-specify only
pre-treatment variables, adjust p-values within each family, and recommend the
simple global policy unless a future experiment validates personalization.

## I translate revenue into an operating threshold

Incremental spend is not incremental profit. The dashboard exposes gross margin,
send cost, and audience size. This makes the economic assumption visible instead
of burying it in a recommendation.
