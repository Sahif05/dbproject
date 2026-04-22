
USE shipping_db;

INSERT INTO Customer (company_name, contact_name, contact_email, contact_phone, country)
VALUES ('Baltic Freight Co.', 'Erik Lindqvist', 'erik@balticfreight.se', '+46-8-1234567', 'Sweden');


INSERT INTO CustomerOrder (customer_id, order_date, origin_port_id, dest_port_id, total_price, order_status)
VALUES (
    (SELECT customer_id FROM Customer WHERE company_name = 'Baltic Freight Co.'),
    NOW(),
    2,
    1,  
    18500.00,
    'pending'
);


INSERT INTO Inspection (container_id, port_id, inspection_date, inspector_name, result, notes)
VALUES (1, 2, NOW(), 'Maria Virtanen', 'pass', 'Demo inspection - routine check');