
-- Revenue and collection rate by hospital (duplicate claims removed).
-- Found: rates range from 32.1% to 36.6%.
SELECT
    f.facility_name,
    ROUND(SUM(b.amount_billed), 2) AS total_billed,
    ROUND(SUM(b.amount_paid), 2) AS total_paid,
    ROUND(100.0 * SUM(b.amount_paid) / SUM(b.amount_billed), 1) AS collection_rate_pct
FROM billing_claims AS b
INNER JOIN encounters AS e ON b.encounter_id = e.encounter_id
INNER JOIN facilities AS f ON e.facility_id = f.facility_id
WHERE b.claim_id IN (
    SELECT MIN(claim_id)
    FROM billing_claims
    GROUP BY encounter_id
)
GROUP BY f.facility_id, f.facility_name
ORDER BY collection_rate_pct;
