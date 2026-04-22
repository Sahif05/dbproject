

USE shipping_db;



DELETE FROM Inspection
WHERE inspection_id = (
    SELECT inspection_id FROM (
        SELECT inspection_id FROM Inspection 
        ORDER BY inspection_id DESC LIMIT 1
    ) AS tmp
);

SELECT COUNT(*) AS remaining_inspections FROM Inspection;


START TRANSACTION;

DELETE FROM Shipment
WHERE order_id IN (
    SELECT order_id FROM CustomerOrder 
    WHERE order_status = 'cancelled' LIMIT 1
);

DELETE FROM CustomerOrder
WHERE order_status = 'cancelled' LIMIT 1;

COMMIT;
