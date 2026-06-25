-- ==============================================================================
-- kpi_queries.sql --> Sales & Revenue Analysis Dashboard : KPI Query Library
-- ==============================================================================
-- Revenue is calculated as : quantity * unit_price * (1 - discount / 100)
-- ===============================================================================


-- -------------------------------------------------------------------------------
-- KPI 1 | TOTAL REVENUE 
-- Returns the single grand-total revenue figure across all transactions.
-- ---------------------------------------------------------------------------------
SELECT 
    ROUND(SUM(quantity * unit_price * (1 - discount / 100)), 2) AS total_revenue
FROM sales;
-- ---------------------------------------------------------------------------------


-- ----------------------------------------------------------------------------------
-- KPI 2 | TOTAL ORDERS & TOTAL UNITS SOLD
-- ----------------------------------------------------------------------------------
SELECT 
    COUNT(*) AS total_orders,
    SUM(quantity) as total_units_sold
FROM sales;
-- -----------------------------------------------------------------------------------


-- -----------------------------------------------------------------------------------
-- KPI 3 | MONTHLY REVENUE TREND 
-- -----------------------------------------------------------------------------------
SELECT 
    DATE_FORMAT(sale_date, '%Y-%m')  as month,
    ROUND(SUM(quantity * unit_price * (1 - discount / 100)), 2) as monthly_revenue,
    COUNT(*) as orders_count
FROM sales
GROUP BY DATE_FORMAT(sale_date, '%Y-%m')
ORDER BY month ASC;
-- --------------------------------------------------------------------------------------


-- ---------------------------------------------------------------------------------------
-- KPI 4 | REVENUE BY PRODUCT CATEGORY
-- ---------------------------------------------------------------------------------------
SELECT 
    p.category,
    ROUND(SUM(s.quantity * s.unit_price * (1 - s.discount / 100)), 2) as revenue,
    COUNT(*) as total_orders
FROM sales s
JOIN products p on s.product_id = p.product_id
GROUP BY p.category
ORDER BY revenue DESC; 
-- -----------------------------------------------------------------------------------------


-- -----------------------------------------------------------------------------------------
-- KPI 5 | TOP 10 PRODUCTS BY REVENUE
-- ------------------------------------------------------------------------------------------
SELECT
    p.product_name,
    p.category,
    ROUND(SUM(s.quantity * s.unit_price * (1 - s.discount / 100)), 2) as revenue,
    SUM(s.quantity) as units_sold
FROM sales s
JOIN products p ON s.product_id = p.product_id
GROUP BY s.product_id, p.product_name, p.category 
ORDER BY revenue DESC
LIMIT 10; 
-- --------------------------------------------------------------------------------------------


-- --------------------------------------------------------------------------------------------
-- KPI 6 | REVENUE BY REGION
-- --------------------------------------------------------------------------------------------
SELECT
    c.region,
    ROUND(SUM( s.quantity * s.unit_price * (1 - s.discount / 100)), 2) as revenue,
    COUNT(DISTINCT s.customer_id) as unique_customers,
    COUNT(*) as total_orders
FROM sales s 
JOIN customers c ON s.customer_id = c.customer_id
GROUP BY c.region
ORDER BY revenue DESC;
-- -----------------------------------------------------------------------------------------------


-- ------------------------------------------------------------------------------------------------
-- KPI 7 | SALES REP PERFORMANCE
-- ------------------------------------------------------------------------------------------------
SELECT 
    r.rep_name,
    r.territory,
    COUNT(*) as deals_closed,
    SUM(s.quantity) as units_sold,
    ROUND(SUM(s.quantity * s.unit_price * (1 - s.discount / 100)), 2) as revenue
FROM sales s 
JOIN sales_rep r on s.rep_id = r.rep_id
GROUP BY s.rep_id,r.rep_name,r.territory
ORDER BY revenue DESC;
-- --------------------------------------------------------------------------------------------------


-- --------------------------------------------------------------------------------------------------
-- KPI 8 | REVENUE BY PAYMENT METHOD
-- Shows which payment method drives the most revenue.
-- ---------------------------------------------------------------------------------------------------
SELECT 
    payment_method,
    COUNT(*) as transactions,
    ROUND(SUM(quantity * unit_price *(1 - discount / 100)), 2) as revenue
FROM sales
GROUP BY payment_method
ORDER BY revenue DESC;
-- -----------------------------------------------------------------------------------------------------


-- ------------------------------------------------------------------------------------------------------
-- KPI 9 | REVENUE BY CUSTOMER SEGMENT
-- Retail vs Wholesale vs Online
-- -----------------------------------------------------------------------------------------------------
SELECT
    c.segment,
    COUNT(DISTINCT c.customer_id) as customers,
    COUNT(*) as total_orders,
    ROUND(SUM(s.quantity * s.unit_price * (1 - s.discount / 100)), 2) as revenue
FROM sales s 
JOIN customers c on s.customer_id = c.customer_id
GROUP BY c.segment
ORDER BY revenue DESC;
-- -------------------------------------------------------------------------------------------------------


-- --------------------------------------------------------------------------------------------------------
-- KPI 10 | AVERAGE ORDER VALUE & UNITS PER ORDER
-- ---------------------------------------------------------------------------------------------------------
SELECT  
    ROUND(SUM(quantity * unit_price * (1 - discount / 100)) / COUNT(*), 2) as avg_order_value,
    ROUND(SUM(quantity) / COUNT(*), 2) as avg_units_per_order
FROM sales;
-- ---------------------------------------------------------------------------------------------------------


-- ----------------------------------------------------------------------------------------------------------
-- KPI 11 | YoY REVENUE GROWTH
-- -----------------------------------------------------------------------------------------------------------
WITH yearly_revenue AS (
    SELECT 
        YEAR(sale_date) as year,
        ROUND(SUM(quantity * unit_price * (1 - discount / 100)), 2) as revenue
        FROM sales
        GROUP BY YEAR(sale_date)       
)
SELECT 
    year,
    revenue,
    LAG(revenue) OVER (ORDER BY year) AS prev_year_revenue,
    ROUND((revenue - LAG(revenue) OVER (ORDER BY year)) / LAG(revenue) OVER (ORDER BY year) * 100, 2) 
    AS yoy_growth_pct
FROM yearly_revenue
ORDER BY year DESC;
-- -----------------------------------------------------------------------------------------------------------------


-- -------------------------------------------------------------------------------------------------------------------
-- KPI 12 | TOP 10 CUSTOMERS BY REVENUE
-- -------------------------------------------------------------------------------------------------------------------
SELECT
    c.customer_name,
    c.region,
    c.segment,
    ROUND(SUM(s.quantity * s.unit_price * (1 - s.discount / 100)), 2) as revenue,
    COUNT(*) as total_orders
FROM sales s 
JOIN customers c ON s.customer_id = c.customer_id
GROUP BY s.customer_id, c.customer_name, c.region, c.segment
ORDER BY revenue DESC
LIMIT 10;
-- -------------------------------------------------------------------------------------------------------------------------


-- ---------------------------------------------------------------------------------------------------------------------------
-- KPI 13 | MONTH - OVER - MONTH GROWTH
-- ----------------------------------------------------------------------------------------------------------------------------
WITH monthly_growth AS (
    SELECT
        DATE_FORMAT(sale_date, '%Y-%m') as month,
        ROUND(SUM(quantity * unit_price * (1 - discount / 100)), 2) revenue
    FROM sales
    GROUP BY DATE_FORMAT(sale_date, '%Y-%m')
)
SELECT 
    month,
    revenue,
    LAG(revenue) OVER (ORDER BY month) AS prev_month_revenue,
    ROUND((revenue - LAG(revenue) OVER (ORDER BY month)) / NULLIF(LAG(revenue) OVER (ORDER BY month),0) * 100, 2)
     as mom_growth_pct
FROM monthly_growth
ORDER BY month DESC
LIMIT 12;
-- ---------------------------------------------------------------------------------------------------------------------------------


-- ------------------------------------------------------------------------------------------------------------------------------------
-- KPI 14 | RECENT SALES (LAST 30 DAYS)
-- --------------------------------------------------------------------------------------------------------------------------------------
SELECT
    ROUND(SUM(quantity * unit_price * (1 - discount / 100)), 2) as revenue,
    COUNT(*) AS transactions
FROM sales
WHERE sale_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY);
-- --------------------------------------------------------------------------------------------------------------------------------------


-- ----------------------------------------------------------------------------------------------------------------------------------------
-- DYNAMIC FILTER TEMPLATE (Region)
-- Used by the python backend to apply region filter 
-- -------------------------------------------------------------------------------------------------------------------------------------------
/* 
SELECT
    DATE_FORMAT(s.sale_date, '%Y-%m')                                  AS month,
    ROUND(SUM(s.quantity * s.unit_price * (1 - s.discount / 100)), 2)  AS monthly_revenue
FROM sales s
JOIN customers c ON s.customer_id = c.customer_id
WHERE c.region = :region_filter
GROUP BY DATE_FORMAT(s.sale_date, '%Y-%m')
ORDER BY month ASC;


*/




