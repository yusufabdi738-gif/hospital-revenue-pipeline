
-- Denied claims and billed amount by denial reason.
-- Found: missing prior authorization is the top reason (190 claims, $719,060).
SELECT
   denial_reason,
    COUNT(*) AS denied_claims,
    ROUND(SUM(amount_billed), 2) AS amount_denied
FROM billing_claims
WHERE claim_status = 'Denied'
  AND claim_id IN (
    SELECT MIN(claim_id)
    FROM billing_claims
    GROUP BY encounter_id
)
GROUP BY denial_reason
ORDER BY denied_claims DESC;