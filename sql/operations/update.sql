

USE shipping_db;



UPDATE CustomerOrder
SET order_status = 'confirmed'
WHERE order_id = 1;




UPDATE Container
SET current_port_id = 1  
WHERE container_id = 5;

SELECT container_id, container_number, current_location, customer
FROM vw_container_tracking
WHERE container_id = 5;

UPDATE Shipment
SET shipment_status = 'delivered'
WHERE voyage_id IN (
    SELECT voyage_id FROM Voyage
    WHERE actual_arrival IS NOT NULL
      AND actual_arrival < NOW()
)
LIMIT 10;

SELECT shipment_status, COUNT(*) AS count
FROM Shipment
GROUP BY shipment_status;