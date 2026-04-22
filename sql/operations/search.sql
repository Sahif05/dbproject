

USE shipping_db;


SET @search_vessel   = 'Megastar';
SET @search_country  = 'Finland';
SET @min_price       = 20000;
SET @date_start      = '2018-04-01';
SET @date_end        = '2018-04-07';
SET @container_owner = 'MSC%';
SET @search_port     = 'Helsinki';


SELECT
    v.voyage_id,
    ves.vessel_name,
    p1.port_name AS departure_port,
    p2.port_name AS arrival_port,
    v.scheduled_departure,
    v.actual_arrival
FROM Voyage v
JOIN Vessel ves ON v.vessel_id = ves.vessel_id
JOIN Port p1 ON v.dep_port_id = p1.port_id
JOIN Port p2 ON v.arr_port_id = p2.port_id
WHERE ves.vessel_name = @search_vessel
ORDER BY v.scheduled_departure DESC
LIMIT 10;


SELECT container_id, container_number, customer, shipment_status
FROM vw_container_tracking
WHERE current_location = @search_port;

SELECT co.order_id, cust.company_name, co.total_price, co.order_status
FROM CustomerOrder co
JOIN Customer cust ON co.customer_id = cust.customer_id
WHERE cust.country = @search_country
  AND co.total_price > @min_price
ORDER BY co.total_price DESC;

