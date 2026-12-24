-- Discharged visits with no claim, largest charges first.
SELECT
    e.encounter_id,
    e.discharge_timestamp,
    e.total_charge
FROM encounters AS e
LEFT JOIN billing_claims AS b
    ON e.encounter_id = b.encounter_id
WHERE b.claim_id IS NULL
  AND e.discharge_timestamp IS NOT NULL 
ORDER BY e.total_charge DESC;




