-- Denial rate by payer (duplicate claims removed).
-- Found: Medicaid had the highest rate (14.6%).
SELECT
    REPLACE(LOWER(TRIM(payer)), ' ', '-') AS clean_payer,
    COUNT(*) AS total_claims,
    SUM(CASE WHEN claim_status = 'Denied' THEN 1 ELSE 0 END) AS denied_claims,
    ROUND(100.0 * SUM(CASE WHEN claim_status = 'Denied' THEN 1 ELSE 0 END) / COUNT(*), 1) AS denial_rate_pct
FROM billing_claims
WHERE  claim_id IN (
    SELECT MIN(claim_id)
    FROM billing_claims
    GROUP BY encounter_id
)
GROUP BY REPLACE(LOWER(TRIM(payer)), ' ', '-')
ORDER BY denial_rate_pct DESC;


