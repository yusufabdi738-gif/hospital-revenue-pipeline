-- Pending claims, oldest first (duplicate claims removed).
-- Age is measured as of 2026-11-30, the last date in the data.
SELECT
    claim_id,
    payer,
    submitted_date,
    amount_billed,
    julianday('2026-11-30') - julianday(submitted_date) AS days_waiting
FROM billing_claims
WHERE claim_status = 'Pending'
    AND claim_id IN (
    SELECT MIN(claim_id)
    FROM billing_claims
    GROUP BY encounter_id
)
ORDER BY days_waiting DESC;
