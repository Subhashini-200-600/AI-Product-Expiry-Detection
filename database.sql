-- =========================================
-- AI-Powered Retail Intelligence & Smart Inventory Management System
-- Database Script
-- =========================================

CREATE DATABASE IF NOT EXISTS inventory_db;
USE inventory_db;

-- =========================================
-- Users Table
-- =========================================

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,
    role VARCHAR(20) DEFAULT 'staff'
);

-- =========================================
-- Products Table
-- =========================================

CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    category VARCHAR(100),
    quantity INT,
    price DECIMAL(10,2),
    expiry_date DATE,
    supplier VARCHAR(100)
);

-- =========================================
-- Sales Table
-- =========================================

CREATE TABLE IF NOT EXISTS sales (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT,
    quantity_sold INT,
    sale_date DATE,
    FOREIGN KEY (product_id) REFERENCES products(id)
);


-- =========================================
-- Categories Table
-- =========================================

CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100)
);

-- =========================================
-- Suppliers Table
-- =========================================

CREATE TABLE IF NOT EXISTS suppliers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    supplier_name VARCHAR(100),
    contact VARCHAR(20),
    email VARCHAR(100)
);

-- =========================================
-- Stock Alerts Table
-- =========================================

CREATE TABLE IF NOT EXISTS stock_alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT,
    alert_type VARCHAR(100),
    message VARCHAR(255),
    alert_date DATE,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- =========================================
-- Customer Behavior Table
-- =========================================

CREATE TABLE IF NOT EXISTS customer_behavior (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT,
    product_id INT,
    purchase_frequency INT,
    purchase_date DATE,
    FOREIGN KEY (product_id) REFERENCES products(id)
);


-- =========================================
-- Update User Passwords
-- =========================================

SET SQL_SAFE_UPDATES = 0;

UPDATE users
SET password = 'subha123'
WHERE email = 'admin@gmail.com';

UPDATE users
SET password = 'staff456'
WHERE email = 'staff@gmail.com';

SET SQL_SAFE_UPDATES = 1;

-- =========================================
-- Insert Product Data
-- =========================================

INSERT IGNORE INTO products
(product_name, category, quantity, price, expiry_date, supplier)
VALUES
('Laptop','Electronics',25,50000,'2027-01-10','Tech Suppliers'),
('Printer','Electronics',15,700,'2027-02-15','Office World'),
('Rice','Grocery',100,60,'2026-12-20','ABC Suppliers'),
('Milk','Dairy',50,30,'2026-08-10','Fresh Dairy');

-- =========================================
-- Insert Sales Data
-- =========================================

SET SQL_SAFE_UPDATES = 0;

DELETE FROM sales;

INSERT INTO sales
(product_id, quantity_sold, sale_date)
VALUES
(1,8,'2026-07-01'),
(1,10,'2026-07-02'),
(1,6,'2026-07-03'),
(2,5,'2026-07-04'),
(2,7,'2026-07-05'),
(1,9,'2026-07-06'),
(2,4,'2026-07-07'),
(1,12,'2026-07-08'),
(2,6,'2026-07-09'),
(1,8,'2026-07-10');

SET SQL_SAFE_UPDATES = 1;

-- =========================================
-- Insert Stock Alert Data
-- =========================================

SET SQL_SAFE_UPDATES = 0;

DELETE FROM stock_alerts;

INSERT INTO stock_alerts
(product_id, alert_type, message, alert_date)
VALUES
(2, 'Low Stock', 'Printer stock is low', '2026-07-10'),
(4, 'Low Stock', 'Milk stock is low', '2026-07-10');

SET SQL_SAFE_UPDATES = 1;


-- =========================================
-- Insert Categories
-- =========================================

INSERT IGNORE INTO categories (category_name)
VALUES
('Electronics'),
('Grocery'),
('Dairy');

-- =========================================
-- Insert Suppliers
-- =========================================

INSERT IGNORE INTO suppliers
(supplier_name, contact, email)
VALUES
('Tech Suppliers', '9876543210', 'tech@example.com'),
('Office World', '9876543211', 'office@example.com'),
('ABC Suppliers', '9876543212', 'abc@example.com'),
('Fresh Dairy', '9876543213', 'fresh@example.com');

-- =========================================
-- Insert Customer Behavior
-- =========================================

INSERT INTO customer_behavior
(customer_id, product_id, purchase_frequency, purchase_date)
VALUES
(101, 1, 5, '2026-07-01'),
(102, 2, 3, '2026-07-02'),
(103, 3, 7, '2026-07-03'),
(104, 4, 2, '2026-07-04');