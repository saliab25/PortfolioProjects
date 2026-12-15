# AWS spending decision | September 21, 2024

**To Finance and Engineering · Retrospective case study · USD**

**Finance:** Keep $27,735 as the working September estimate. I would not lower it based on this week's smaller bill. Confirm how much promotional credit remains and when it expires. If the higher runtime persists and credits cannot cover it, revise upward. If the workloads have stopped, use the confirmed shutdown date to update the remaining nine days.

**Engineering:** Spend the one available investigation on EC2 in the Atlas Orion subaccount. Ask the owner of the workloads tagged PeoriaData to compare job schedules, instance launches and shutdowns in us-east-1 for September 8–14 and 15–21. Determine whether the extra hours reflect planned work, repeated runs or capacity left running. If the hours match planned demand, document the expected end date rather than assuming waste.

## Why the bill is misleading

The weekly AWS bill fell $927.14. EC2 alone fell $1,114.14, even as its usage charges rose $12,203.01. Additional promotional credits offset $13,317.15. RDS had the largest net increase at $128.63, but the much larger change in EC2 activity poses the more important forecasting question.

| On-Demand Linux instance | Extra hours | Unchanged hourly rate | Added charge |
|---|---:|---:|---:|
| g5.4xlarge | 1,612.25 | $1.624 | $2,618.29 |
| c5.12xlarge | 1,240.90 | $2.040 | $2,531.43 |

Together these items explain 42.2% of the EC2 usage increase. The tag is a routing lead, not proof of team ownership. The bill cannot tell me whether the workloads were useful or avoidable.

## Forecast review after close

I projected the first 21 days of net charges over 30 days. The $27,734.79 estimate fell $3,410.14 short of the $31,144.93 final total. Daily usage charges rose faster in dollars than daily credits over the final nine days. Next time I would ask for the credit schedule and workload plans before revising the estimate.

Source: [FinOps Foundation FOCUS 1.0 sample](https://github.com/FinOps-Open-Cost-and-Usage-Spec/FOCUS-Sample-Data/tree/main/FOCUS-1.0), anonymized AWS data. Charge dates in a finalized export cannot reconstruct a live snapshot. One month does not establish forecast accuracy.
