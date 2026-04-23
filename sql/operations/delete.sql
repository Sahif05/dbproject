USE shipping_db;


DELETE FROM Inspection
ORDER BY inspection_id DESC
LIMIT 1;


SELECT COUNT(*) AS remaining_inspections FROM Inspection;