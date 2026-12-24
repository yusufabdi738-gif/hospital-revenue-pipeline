-- Pending claims grouped by age, as of 2026-11-30.
-- Found: claims over 90 days hold the most money ($1,952,087).
SELECT
    CASE
        WHEN julianday('2026-11-30') - julianday(submitted_date) <= 30 THEN '0-30'
        WHEN julianday('2026-11-30') - julianday(submitted_date) <= 60 THEN '31-60'
        WHEN julianday('2026-11-30') - julianday(submitted_date) <= 90 THEN '61-90'
        ELSE '90+'
    END AS age_group,
    COUNT(*) AS claims,
    ROUND(SUM(amount_billed), 2) AS amount_waiting
FROM billing_claims
WHERE claim_status = 'Pending'
  AND  claim_id IN (
    SELECT MIN(claim_id)
    FROM billing_claims
    GROUP BY encounter_id
)
GROUP BY age_group
ORDER BY MIN(julianday('2026-11-30') - julianday(submitted_date));