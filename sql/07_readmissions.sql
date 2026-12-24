-- Inpatient readmissions within 30 days of the previous discharge.
-- Excludes overlapping stays (admitted before the previous discharge).
-- Found: 222 readmissions from 174 patients.
WITH inpatient AS (
    SELECT patient_id, admit_timestamp, discharge_timestamp
    FROM encounters
    WHERE encounter_type = 'Inpatient'
),
with_previous AS (
SELECT
    patient_id,
    admit_timestamp,
    discharge_timestamp,
    LAG(discharge_timestamp) OVER (PARTITION BY patient_id ORDER BY admit_timestamp) AS previous_discharge
FROM inpatient
)
SELECT
    patient_id,
    admit_timestamp,
    previous_discharge,
    ROUND(julianday(admit_timestamp) - julianday(previous_discharge), 1) AS days_since_discharge
FROM with_previous
WHERE julianday(admit_timestamp) - julianday(previous_discharge) <= 30
    AND julianday(admit_timestamp) - julianday(previous_discharge) >= 0
ORDER BY days_since_discharge;