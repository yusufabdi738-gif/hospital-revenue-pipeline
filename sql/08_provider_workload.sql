-- Visits and total charges per provider, busiest first.
-- Found: Dr. Omar Rodriguez had the most visits (431).
SELECT
    p.provider_name,
    p.department,
    COUNT(e.encounter_id) AS visits,
    ROUND(SUM(e.total_charge), 2) AS total_charges
FROM providers AS p
LEFT JOIN encounters AS e ON p.provider_id = e.provider_id
GROUP BY p.provider_id, p.provider_name, p.department
ORDER BY visits DESC;