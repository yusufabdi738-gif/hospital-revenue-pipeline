-- Total discharged visits never billed.
-- Found: 164 visits, $771,069 in charges.
SELECT
    COUNT(*) AS unbilled_visits,
    ROUND(SUM(e.total_charge), 2) AS unbilled_charges
FROM encounters AS e
LEFT JOIN billing_claims AS b
    ON e.encounter_id = b.encounter_id
WHERE b.claim_id IS NULL
  AND e.discharge_timestamp IS NOT NULL;
