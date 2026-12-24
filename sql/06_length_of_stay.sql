-- Average length of stay by visit type.
-- Excludes patients still admitted and discharges dated before admission.
-- Found: inpatient stays average 4.11 days.
SELECT
    encounter_type,
    COUNT(*) AS visits,
    ROUND(AVG(julianday(discharge_timestamp) - julianday(admit_timestamp)), 2) AS avg_stay_days
FROM encounters
WHERE discharge_timestamp IS NOT NULL 
  AND discharge_timestamp >= admit_timestamp
GROUP BY encounter_type
ORDER BY avg_stay_days DESC;