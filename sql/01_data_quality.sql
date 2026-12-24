

-- Check 1: Missing insurance type
-- Found: 223 of 3,000 patients (7.4%). NULL means self-pay, so not an error.
SELECT
    COUNT(*) AS total_patients,
    COUNT(insurance_type) AS has_insurance,
    COUNT(*) - COUNT(insurance_type) AS missing_insurance,
    ROUND(100.0 * (COUNT(*)- COUNT(insurance_type)) / COUNT(*), 1) AS pct_missing
FROM patients;



-- Check 2: Payer name spellings
-- Found: 13 spellings, caused by extra spaces, mixed case, and a missing dash.
SELECT
    payer,
    LENGTH(payer) AS name_length,
    COUNT(*) AS claim_count
FROM billing_claims
GROUP BY payer
ORDER BY payer DESC;



-- Check 3: Payer names after cleaning
-- Found: 4 real payers. TRIM, LOWER, and REPLACE combine the 13 spellings.
SELECT
    REPLACE(LOWER(TRIM(payer)), ' ', '-') AS clean_payer,
    COUNT(*) AS claim_count
FROM billing_claims
GROUP BY REPLACE(LOWER(TRIM(payer)),' ', '-')
ORDER BY claim_count DESC;


-- Check 4: Visits with more than one claim
-- Found: 45 visits, each with 2 claims.
SELECT
    encounter_id,
    COUNT(*) AS claim_count
FROM billing_claims
GROUP BY encounter_id
HAVING COUNT(*) > 1
ORDER BY claim_count DESC, encounter_id;


-- Check 5: Closer look at one of those visits (500116)
-- Found: every column matches except claim_id, so it was entered twice.
SELECT *
FROM billing_claims
WHERE encounter_id = 500116;


-- Check 6: Are all 45 exact copies?
-- Found: yes. Count each claim once in revenue queries.
SELECT
    encounter_id,
    COUNT(*) AS copies
FROM billing_claims
GROUP BY encounter_id, payer, claim_status, submitted_date,
         paid_date, amount_billed, amount_paid, denial_reason
HAVING COUNT(*) > 1
ORDER BY encounter_id;



-- Check 7: Discharge before admission
-- Found: 7 visits. Leave them out of length of stay.
SELECT
    encounter_id,
    encounter_type,
    admit_timestamp,
    discharge_timestamp
FROM encounters
WHERE discharge_timestamp < admit_timestamp
ORDER BY encounter_id;


-- Check 8: Patients still admitted
-- Found: 3 visits with no discharge time. Not an error.
SELECT COUNT(*) AS still_admitted
FROM encounters
WHERE discharge_timestamp IS NULL;



-- Check 9: Claims submitted before admission
-- Found: 6 claims, all for patients admitted on 2026-11-30. Cause unknown.
SELECT
    b.claim_id,
    b.encounter_id,
    b.submitted_date,
    e.admit_timestamp
FROM billing_claims AS b
INNER JOIN encounters AS e
    ON b.encounter_id = e.encounter_id
WHERE b.submitted_date < DATE(e.admit_timestamp)
ORDER BY b.claim_id;