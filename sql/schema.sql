CREATE DATABASE IF NOT EXISTS sales_db;
USE sales_db;

-- TABLE FOR PRODUCT DETAILS 
CREATE TABLE products(
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    product_name VARCHAR(255) NOT NULL UNIQUE,
    category VARCHAR(100) NOT NULL, -- Like (Electronics,Cloths,Furniture,Mobiles,Beauty)
    unit_price DECIMAL(10,2) NOT NULL CHECK(unit_price > 0) 
);

-- TABLE FOR CUSTOMER DETAILS 

CREATE TABLE customers (
    customer_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_name VARCHAR(255) NOT NULL,
    region VARCHAR(100) NOT NULL,
    segment VARCHAR(20) CHECK( segment in ('Retail','Wholesale','Online')) NOT NULL -- Retail/ wholesale / Online 
);

-- TABLE FOR SALES REPRESENTATIVE DETAILS

CREATE TABLE sales_rep(
    rep_id INT PRIMARY KEY AUTO_INCREMENT,
    rep_name VARCHAR(255) NOT NULL,
    territory VARCHAR(100) NOT NULL -- Area Where sales_representative works
);

-- TABLE FOR SALES DETAILS

CREATE TABLE sales(
    sale_id INT PRIMARY KEY AUTO_INCREMENT,
    sale_date DATE NOT NULL,
    product_id INT NOT NULL,
    customer_id INT NOT NULL,
    rep_id INT NOT NULL,
    quantity INT NOT NULL CHECK (quantity > 0), -- Number of same products a customer is buying 
    unit_price DECIMAL(10,2) NOT NULL CHECK(unit_price >= 0),
    discount DECIMAL(5,2) DEFAULT 0 CHECK(discount >= 0), -- Discount price on the sale if It has. And it is in percentag
    payment_method ENUM(
                    'Cash',
                    'Credit Card',
                    'Debit Card',
                    'UPI',
                    'Net Banking'
                ) NOT NULL,
    FOREIGN KEY (product_id) REFERENCES products(product_id), -- product id is referensed from products table
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id), -- customer id is referensed from customers table
    FOREIGN KEY (rep_id) REFERENCES sales_rep(rep_id) -- sales representative id is referensed from sales__rep table
);