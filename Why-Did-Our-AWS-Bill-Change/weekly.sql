-- Replace the preview below with your own query.
-- Week 1 covers September 8-14. Week 2 covers September 15-21.
-- Aim for Service | Week 1 billed cost | Week 2 billed cost | Dollar change
SELECT ServiceName, ChargePeriodStart, BilledCost, ChargeCategory
FROM aws_raw
WHERE ChargePeriodStart >= DATE '2024-09-08'
  AND ChargePeriodStart < DATE '2024-09-22'
LIMIT 5;
