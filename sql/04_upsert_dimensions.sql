USE dw;

-- 1. Load customer dimension
INSERT INTO dim_customer (
    customer_id,
    company_name,
    contact_name,
    contact_title,
    city,
    region,
    country
)
SELECT
    TRIM(customerID),
    NULLIF(TRIM(companyName), ''),
    NULLIF(TRIM(contactName), ''),
    NULLIF(TRIM(contactTitle), ''),
    NULLIF(TRIM(city), ''),
    NULLIF(TRIM(region), ''),
    NULLIF(TRIM(country), '')
FROM stg.customers
WHERE NULLIF(TRIM(customerID), '') IS NOT NULL
ON DUPLICATE KEY UPDATE
    company_name = VALUES(company_name),
    contact_name = VALUES(contact_name),
    contact_title = VALUES(contact_title),
    city = VALUES(city),
    region = VALUES(region),
    country = VALUES(country);


-- 2. Load employee dimension
INSERT INTO dim_employee (
    employee_id,
    first_name,
    last_name,
    title,
    city,
    country,
    reports_to
)
SELECT
    CAST(TRIM(employeeID) AS UNSIGNED),
    NULLIF(TRIM(firstName), ''),
    NULLIF(TRIM(lastName), ''),
    NULLIF(TRIM(title), ''),
    NULLIF(TRIM(city), ''),
    NULLIF(TRIM(country), ''),
    CAST(
        NULLIF(
            NULLIF(UPPER(TRIM(reportsTo)), 'NULL'),
            ''
        ) AS UNSIGNED
    )
FROM stg.employees
WHERE NULLIF(TRIM(employeeID), '') IS NOT NULL
ON DUPLICATE KEY UPDATE
    first_name = VALUES(first_name),
    last_name = VALUES(last_name),
    title = VALUES(title),
    city = VALUES(city),
    country = VALUES(country),
    reports_to = VALUES(reports_to);


-- 3. Load category dimension
INSERT INTO dim_category (
    category_id,
    category_name,
    description
)
SELECT
    CAST(TRIM(categoryID) AS UNSIGNED),
    NULLIF(TRIM(categoryName), ''),
    description
FROM stg.categories
WHERE NULLIF(TRIM(categoryID), '') IS NOT NULL
ON DUPLICATE KEY UPDATE
    category_name = VALUES(category_name),
    description = VALUES(description);


-- 4. Load product dimension
-- Category surrogate key is resolved through dim_category.
INSERT INTO dim_product (
    product_id,
    product_name,
    category_key,
    supplier_id,
    quantity_per_unit,
    unit_price,
    units_in_stock,
    units_on_order,
    reorder_level,
    discontinued
)
SELECT
    CAST(TRIM(p.productID) AS UNSIGNED),
    NULLIF(TRIM(p.productName), ''),
    c.category_key,
    CAST(NULLIF(TRIM(p.supplierID), '') AS UNSIGNED),
    NULLIF(TRIM(p.quantityPerUnit), ''),
    CAST(NULLIF(TRIM(p.unitPrice), '') AS DECIMAL(10,2)),
    CAST(NULLIF(TRIM(p.unitsInStock), '') AS SIGNED),
    CAST(NULLIF(TRIM(p.unitsOnOrder), '') AS SIGNED),
    CAST(NULLIF(TRIM(p.reorderLevel), '') AS SIGNED),
    CAST(
        COALESCE(NULLIF(TRIM(p.discontinued), ''), '0')
        AS UNSIGNED
    )
FROM stg.products AS p
LEFT JOIN dim_category AS c
    ON c.category_id = CAST(TRIM(p.categoryID) AS UNSIGNED)
WHERE NULLIF(TRIM(p.productID), '') IS NOT NULL
ON DUPLICATE KEY UPDATE
    product_name = VALUES(product_name),
    category_key = VALUES(category_key),
    supplier_id = VALUES(supplier_id),
    quantity_per_unit = VALUES(quantity_per_unit),
    unit_price = VALUES(unit_price),
    units_in_stock = VALUES(units_in_stock),
    units_on_order = VALUES(units_on_order),
    reorder_level = VALUES(reorder_level),
    discontinued = VALUES(discontinued);


-- 5. Load shipper dimension
INSERT INTO dim_shipper (
    shipper_id,
    company_name,
    phone
)
SELECT
    CAST(TRIM(shipperID) AS UNSIGNED),
    NULLIF(TRIM(companyName), ''),
    NULLIF(TRIM(phone), '')
FROM stg.shippers
WHERE NULLIF(TRIM(shipperID), '') IS NOT NULL
ON DUPLICATE KEY UPDATE
    company_name = VALUES(company_name),
    phone = VALUES(phone);
