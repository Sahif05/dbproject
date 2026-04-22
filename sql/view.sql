USE shipping_db;

DROP VIEW IF EXISTS vw_voyage_summary;
DROP VIEW IF EXISTS vw_container_tracking;
DROP VIEW IF EXISTS vw_delayed_voyages;
DROP VIEW IF EXISTS vw_customer_order_summary;


CREATE VIEW vw_container_tracking AS
SELECT 
    c.container_id,
    c.container_number,
    c.container_type,
    c.weight_kg,
    cust.company_name AS customer,
    co.order_id,
    co.order_status,
    s.shipment_id,
    s.shipment_status,
    s.bill_of_lading,
    ves.vessel_name,
    p_dep.port_name AS origin_port,
    p_arr.port_name AS destination_port,
    p_current.port_name AS current_location,
    v.scheduled_arrival AS eta
FROM Container c
JOIN Shipment s ON c.shipment_id = s.shipment_id
JOIN CustomerOrder co ON s.order_id = co.order_id
JOIN Customer cust ON co.customer_id = cust.customer_id
JOIN Voyage v ON s.voyage_id = v.voyage_id
JOIN Vessel ves ON v.vessel_id = ves.vessel_id
JOIN Port p_dep ON v.dep_port_id = p_dep.port_id
JOIN Port p_arr ON v.arr_port_id = p_arr.port_id
LEFT JOIN Port p_current ON c.current_port_id = p_current.port_id;

CREATE VIEW vw_delayed_voyages AS
SELECT 
    v.voyage_id,
    ves.vessel_name,
    p1.port_name AS departure_port,
    p2.port_name AS arrival_port,
    v.scheduled_departure,
    v.actual_departure,
    v.scheduled_arrival,
    v.actual_arrival,
    TIMESTAMPDIFF(MINUTE, v.scheduled_arrival, v.actual_arrival) AS delay_minutes
FROM Voyage v
JOIN Vessel ves ON v.vessel_id = ves.vessel_id
JOIN Port p1 ON v.dep_port_id = p1.port_id
JOIN Port p2 ON v.arr_port_id = p2.port_id
WHERE v.actual_arrival IS NOT NULL
  AND v.actual_arrival > v.scheduled_arrival;