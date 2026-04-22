
USE shipping_db;



SELECT
    ves.vessel_name,
    COUNT(v.voyage_id) AS total_voyages,
    ROUND(AVG(TIMESTAMPDIFF(MINUTE, v.actual_departure, v.actual_arrival)), 1) 
        AS avg_duration_minutes
FROM Vessel ves
LEFT JOIN Voyage v ON ves.vessel_id = v.vessel_id
    AND v.actual_arrival IS NOT NULL
GROUP BY ves.vessel_id, ves.vessel_name
ORDER BY total_voyages DESC;


SELECT
    ves.vessel_name,
    COUNT(*) AS total_completed_voyages,
    SUM(CASE WHEN v.actual_arrival <= v.scheduled_arrival THEN 1 ELSE 0 END) AS on_time,
    SUM(CASE WHEN v.actual_arrival >  v.scheduled_arrival THEN 1 ELSE 0 END) AS delayed,
    ROUND(
        100.0 * SUM(CASE WHEN v.actual_arrival <= v.scheduled_arrival THEN 1 ELSE 0 END) 
        / COUNT(*), 
    2) AS on_time_percentage
FROM Voyage v
JOIN Vessel ves ON v.vessel_id = ves.vessel_id
WHERE v.actual_arrival IS NOT NULL
GROUP BY ves.vessel_id, ves.vessel_name
ORDER BY on_time_percentage DESC;



SELECT
    container_type,
    COUNT(*) AS count,
    ROUND(AVG(weight_kg), 2) AS avg_weight_kg,
    SUM(weight_kg) AS total_weight_kg
FROM Container
GROUP BY container_type
ORDER BY count DESC;


