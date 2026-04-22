DROP DATABASE IF EXISTS shipping_db;
CREATE DATABASE shipping_db;
USE shipping_db;

CREATE TABLE Port (
    port_id INT PRIMARY KEY AUTO_INCREMENT,
    unlocode CHAR(5) NOT NULL UNIQUE,
    port_name VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL,
    country_code CHAR(2) NOT NULL,
    INDEX idx_port_country (country_code)
)

CREATE TABLE Vessel (
    vessel_id INT PRIMARY KEY AUTO_INCREMENT,
    imo VARCHAR(10) NOT NULL UNIQUE,
    vessel_name VARCHAR(100) NOT NULL,
    INDEX idx_vessel_name (vessel_name)
);

CREATE TABLE Voyage (
    voyage_id INT PRIMARY KEY AUTO_INCREMENT,
    vessel_id INT NOT NULL,
    dep_port_id INT NOT NULL,
    arr_port_id INT NOT NULL,
    
    scheduled_departure DATETIME NOT NULL,
    estimated_departure  DATETIME,
    actual_departure     DATETIME,
    scheduled_arrival    DATETIME NOT NULL,
    estimated_arrival    DATETIME,
    actual_arrival       DATETIME,
    
    FOREIGN KEY (vessel_id)   REFERENCES Vessel(vessel_id),
    FOREIGN KEY (dep_port_id) REFERENCES Port(port_id),
    FOREIGN KEY (arr_port_id) REFERENCES Port(port_id),
    
    CONSTRAINT chk_different_ports CHECK (dep_port_id <> arr_port_id),
    
    INDEX idx_voyage_vessel (vessel_id),
    INDEX idx_voyage_schedule (scheduled_departure)
);

CREATE TABLE Customer (
    customer_id INT PRIMARY KEY AUTO_INCREMENT,
    company_name VARCHAR(150) NOT NULL,
    contact_name VARCHAR(100),
    contact_email VARCHAR(150) NOT NULL UNIQUE,
    contact_phone VARCHAR(30),
    country VARCHAR(100) NOT NULL,
    
    INDEX idx_customer_country (country)
);

CREATE TABLE CustomerOrder (
    order_id       INT PRIMARY KEY AUTO_INCREMENT,
    customer_id    INT NOT NULL,
    order_date     DATETIME NOT NULL,
    origin_port_id INT NOT NULL,
    dest_port_id   INT NOT NULL,
    total_price    DECIMAL(12, 2) NOT NULL,
    order_status   ENUM('pending', 'confirmed', 'in_transit', 'delivered', 'cancelled') 
    NOT NULL DEFAULT 'pending',
    
    FOREIGN KEY (customer_id)    REFERENCES Customer(customer_id),
    FOREIGN KEY (origin_port_id) REFERENCES Port(port_id),
    FOREIGN KEY (dest_port_id)   REFERENCES Port(port_id),
    
    CONSTRAINT chk_order_different_ports CHECK (origin_port_id <> dest_port_id),
    CONSTRAINT chk_order_price_positive  CHECK (total_price >= 0),
    
    INDEX idx_order_customer (customer_id),
    INDEX idx_order_status (order_status)
);

CREATE TABLE Shipment (
    shipment_id       INT PRIMARY KEY AUTO_INCREMENT,
    order_id          INT NOT NULL,
    voyage_id         INT NOT NULL,
    shipment_status   ENUM('booked', 'loaded', 'departed', 'arrived', 'delivered')
                      NOT NULL DEFAULT 'booked',
    bill_of_lading    VARCHAR(30) UNIQUE,
    
    FOREIGN KEY (order_id)  REFERENCES CustomerOrder(order_id),
    FOREIGN KEY (voyage_id) REFERENCES Voyage(voyage_id),
    
    INDEX idx_shipment_order  (order_id),
    INDEX idx_shipment_voyage (voyage_id)
);

CREATE TABLE Container (
    container_id       INT PRIMARY KEY AUTO_INCREMENT,
    container_number   CHAR(11) NOT NULL UNIQUE,
    container_type     ENUM('20GP', '40GP', '40HC', '20RF', '40RF') NOT NULL,
    shipment_id        INT NOT NULL,
    current_port_id    INT,
    weight_kg          DECIMAL(10, 2),
    
    FOREIGN KEY (shipment_id)     REFERENCES Shipment(shipment_id),
    FOREIGN KEY (current_port_id) REFERENCES Port(port_id),
    
    CONSTRAINT chk_container_weight CHECK (weight_kg IS NULL OR weight_kg >= 0),
    
    INDEX idx_container_shipment (shipment_id),
    INDEX idx_container_port     (current_port_id)
);

CREATE TABLE Inspection (
    inspection_id    INT PRIMARY KEY AUTO_INCREMENT,
    container_id     INT NOT NULL,
    port_id          INT NOT NULL,
    inspection_date  DATETIME NOT NULL,
    inspector_name   VARCHAR(100) NOT NULL,
    result           ENUM('pass', 'fail', 'hold') NOT NULL,
    notes            TEXT,
    
    FOREIGN KEY (container_id) REFERENCES Container(container_id),
    FOREIGN KEY (port_id)      REFERENCES Port(port_id),
    
    INDEX idx_inspection_container (container_id),
    INDEX idx_inspection_date      (inspection_date)
);