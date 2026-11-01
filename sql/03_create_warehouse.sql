USE dw;

-- 1. Customer dimension
CREATE TABLE IF NOT EXISTS dim_customer (
    customer_key INT AUTO_INCREMENT PRIMARY KEY,
    customer_id CHAR(5) NOT NULL UNIQUE,
    company_name VARCHAR(40) NOT NULL,
    contact_name VARCHAR(30),
    contact_title VARCHAR(30),
    city VARCHAR(100),
    region VARCHAR(15),
    country VARCHAR(15)
);

-- 2. Employee dimension
CREATE TABLE IF NOT EXISTS dim_employee (
    employee_key INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT NOT NULL UNIQUE,
    first_name VARCHAR(10) NOT NULL,
    last_name VARCHAR(20) NOT NULL,
    title VARCHAR(30),
    city VARCHAR(15),
    country VARCHAR(15),
    reports_to INT
);

-- 3. Category dimension
CREATE TABLE IF NOT EXISTS dim_category (
    category_key INT AUTO_INCREMENT PRIMARY KEY,
    category_id INT NOT NULL UNIQUE,
    category_name VARCHAR(15) NOT NULL,
    description TEXT
);

-- 4. Product dimension
CREATE TABLE IF NOT EXISTS dim_product (
    product_key INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL UNIQUE,
    product_name VARCHAR(40) NOT NULL,
    category_key INT,
    supplier_id INT,
    quantity_per_unit VARCHAR(20),
    unit_price DECIMAL(10,2),
    units_in_stock SMALLINT,
    units_on_order SMALLINT,
    reorder_level SMALLINT,
    discontinued BIT NOT NULL,
    FOREIGN KEY (category_key)
        REFERENCES dim_category(category_key)
);

-- 5. Shipper dimension
CREATE TABLE IF NOT EXISTS dim_shipper (
    shipper_key INT AUTO_INCREMENT PRIMARY KEY,
    shipper_id INT NOT NULL UNIQUE,
    company_name VARCHAR(40) NOT NULL,
    phone VARCHAR(24)
);

-- 6. Date dimension
CREATE TABLE IF NOT EXISTS dim_date (
    date_key INT PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    year SMALLINT NOT NULL,
    quarter TINYINT NOT NULL,
    month TINYINT NOT NULL,
    month_name VARCHAR(20) NOT NULL,
    day_of_month TINYINT NOT NULL,
    day_of_week TINYINT NOT NULL,
    day_name VARCHAR(20) NOT NULL,
    week_of_year TINYINT NOT NULL,
    is_weekend BOOLEAN NOT NULL,
    fiscal_year SMALLINT NOT NULL,
    fiscal_quarter TINYINT NOT NULL,
    fiscal_period TINYINT NOT NULL,
    day_of_year SMALLINT NOT NULL,
    is_month_start BOOLEAN NOT NULL,
    is_month_end BOOLEAN NOT NULL
);

-- 7. Sales fact table
CREATE TABLE IF NOT EXISTS fact_sales (
    sales_key BIGINT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_key INT NOT NULL,
    customer_key INT NOT NULL,
    employee_key INT NOT NULL,
    shipper_key INT,
    order_date_key INT,
    quantity SMALLINT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    discount DECIMAL(8,4) NOT NULL,
    gross_amount DECIMAL(14,2) NOT NULL,
    net_amount DECIMAL(14,2) NOT NULL,

    UNIQUE KEY uq_order_product (order_id, product_key),

    FOREIGN KEY (product_key)
        REFERENCES dim_product(product_key),
    FOREIGN KEY (customer_key)
        REFERENCES dim_customer(customer_key),
    FOREIGN KEY (employee_key)
        REFERENCES dim_employee(employee_key),
    FOREIGN KEY (shipper_key)
        REFERENCES dim_shipper(shipper_key),
    FOREIGN KEY (order_date_key)
        REFERENCES dim_date(date_key)
);

-- 8. Generate calendar dates from 1990-01-01 to 9999-12-31.
-- Existing dates are preserved by INSERT IGNORE.
-- Fiscal attributes currently follow the calendar year.

SET SESSION cte_max_recursion_depth = 10000;

INSERT IGNORE INTO dim_date (
    date_key,
    full_date,
    year,
    quarter,
    month,
    month_name,
    day_of_month,
    day_of_week,
    day_name,
    week_of_year,
    is_weekend,
    fiscal_year,
    fiscal_quarter,
    fiscal_period,
    day_of_year,
    is_month_start,
    is_month_end
)
WITH RECURSIVE years AS (
    SELECT 1990 AS calendar_year
    UNION ALL
    SELECT calendar_year + 1
    FROM years
    WHERE calendar_year < 9999
),
digits AS (
    SELECT 0 AS n UNION ALL SELECT 1 UNION ALL SELECT 2
    UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5
    UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8
    UNION ALL SELECT 9
),
day_offsets AS (
    SELECT d1.n + 10 * d2.n + 100 * d3.n AS day_offset
    FROM digits AS d1
    CROSS JOIN digits AS d2
    CROSS JOIN digits AS d3
    WHERE d1.n + 10 * d2.n + 100 * d3.n <= 365
),
calendar AS (
    SELECT DATE_ADD(
        STR_TO_DATE(CONCAT(y.calendar_year, '-01-01'), '%Y-%m-%d'),
        INTERVAL offs.day_offset DAY
    ) AS calendar_date
    FROM years AS y
    CROSS JOIN day_offsets AS offs
    WHERE offs.day_offset < DAYOFYEAR(
        STR_TO_DATE(CONCAT(y.calendar_year, '-12-31'), '%Y-%m-%d')
    )
)
SELECT
    CAST(DATE_FORMAT(calendar_date, '%Y%m%d') AS UNSIGNED),
    calendar_date,
    YEAR(calendar_date),
    QUARTER(calendar_date),
    MONTH(calendar_date),
    MONTHNAME(calendar_date),
    DAYOFMONTH(calendar_date),
    DAYOFWEEK(calendar_date),
    DAYNAME(calendar_date),
    WEEK(calendar_date, 3),
    CASE WHEN DAYOFWEEK(calendar_date) IN (1, 7)
         THEN 1 ELSE 0 END,
    YEAR(calendar_date),
    QUARTER(calendar_date),
    MONTH(calendar_date),
    DAYOFYEAR(calendar_date),
    CASE WHEN DAYOFMONTH(calendar_date) = 1
         THEN 1 ELSE 0 END,
    CASE WHEN calendar_date = LAST_DAY(calendar_date)
         THEN 1 ELSE 0 END
FROM calendar;
