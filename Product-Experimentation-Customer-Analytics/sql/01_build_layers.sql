CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS mart;

CREATE OR REPLACE TABLE raw.hillstrom AS
SELECT ROW_NUMBER() OVER () AS customer_id, *
FROM read_csv('{{SOURCE_CSV}}', header = true, auto_detect = true);

CREATE OR REPLACE TABLE staging.experiment AS
SELECT
    customer_id,
    CAST(segment AS VARCHAR) AS exposure,
    CAST(conversion AS INTEGER) AS conversion,
    CAST(visit AS INTEGER) AS visit,
    CAST(spend AS DOUBLE) AS revenue,
    CAST(recency AS INTEGER) AS recency_months,
    CAST(history AS DOUBLE) AS prior_spend,
    CAST(history_segment AS VARCHAR) AS prior_spend_band,
    CAST(channel AS VARCHAR) AS prior_channel,
    CASE WHEN zip_code = 'Surburban' THEN 'Suburban' ELSE zip_code END AS geography,
    CAST(newbie AS INTEGER) AS is_new_customer,
    CAST(mens AS INTEGER) AS bought_mens,
    CAST(womens AS INTEGER) AS bought_womens,
    CASE
        WHEN mens = 1 AND womens = 1 THEN 'Both categories'
        WHEN mens = 1 THEN 'Mens only'
        WHEN womens = 1 THEN 'Womens only'
        ELSE 'No category history'
    END AS customer_affinity,
    CASE
        WHEN recency BETWEEN 1 AND 3 THEN '1-3 months'
        WHEN recency BETWEEN 4 AND 6 THEN '4-6 months'
        WHEN recency BETWEEN 7 AND 9 THEN '7-9 months'
        ELSE '10-12 months'
    END AS recency_band
FROM raw.hillstrom;

CREATE OR REPLACE TABLE mart.customer_cohort AS
SELECT
    customer_id,
    exposure,
    conversion,
    visit,
    revenue AS spend,
    recency_months AS recency,
    prior_spend AS history,
    prior_spend_band AS history_segment,
    prior_channel AS channel,
    geography AS zip_code,
    is_new_customer AS newbie,
    bought_mens AS mens,
    bought_womens AS womens,
    customer_affinity,
    recency_band
FROM staging.experiment;
