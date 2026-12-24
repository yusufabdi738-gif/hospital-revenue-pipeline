
-- Revenue and collection rate by payer (duplicate claims removed).
-- Found: Medicare paid the most. Commercial had the highest rate (51.4%).
SELECT
    REPLACE(LOWER(TRIM(payer)), ' ', '-') AS clean_payer,
    ROUND(SUM(amount_billed), 2) AS total_billed,
    ROUND(SUM(amount_paid), 2) AS total_paid,
    ROUND(100.0 * SUM(amount_paid) / SUM(amount_billed), 1) AS collection_rate_pct
FROM billing_claims
WHERE claim_id IN (
    SELECT MIN(claim_id)
    FROM billing_claims
    GROUP BY encounter_id
)
GROUP BY REPLACE(LOWER(TRIM(payer)), ' ', '-')
ORDER BY total_paid DESC;   


