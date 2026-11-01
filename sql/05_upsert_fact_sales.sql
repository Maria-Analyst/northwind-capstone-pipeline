USE dw;

INSERT INTO fact_sales (
    order_id,
    product_key,
    customer_key,
    employee_key,
    shipper_key,
    order_date_key,
    quantity,
    unit_price,
    discount,
    gross_amount,
    net_amount
)
SELECT
    CAST(TRIM(o.orderID) AS UNSIGNED),
    p.product_key,
    c.customer_key,
    e.employee_key,
    s.shipper_key,
    CAST(
        REPLACE(LEFT(TRIM(o.orderDate), 10), '-', '')
        AS UNSIGNED
    ),
    CAST(TRIM(od.quantity) AS UNSIGNED),
    CAST(TRIM(od.unitPrice) AS DECIMAL(10,2)),
    CAST(TRIM(od.discount) AS DECIMAL(8,4)),
    ROUND(
        CAST(TRIM(od.unitPrice) AS DECIMAL(10,2))
        * CAST(TRIM(od.quantity) AS UNSIGNED),
        2
    ),
    ROUND(
        CAST(TRIM(od.unitPrice) AS DECIMAL(10,2))
        * CAST(TRIM(od.quantity) AS UNSIGNED)
        * (
            1 - CAST(TRIM(od.discount) AS DECIMAL(8,4))
        ),
        2
    )
FROM stg.orders AS o
JOIN stg.order_details AS od
    ON TRIM(o.orderID) = TRIM(od.orderID)
JOIN dim_product AS p
    ON p.product_id = CAST(TRIM(od.productID) AS UNSIGNED)
JOIN dim_customer AS c
    ON c.customer_id = TRIM(o.customerID)
JOIN dim_employee AS e
    ON e.employee_id = CAST(TRIM(o.employeeID) AS UNSIGNED)
JOIN dim_shipper AS s
    ON s.shipper_id = CAST(TRIM(o.shipVia) AS UNSIGNED)
JOIN dim_date AS d
    ON d.date_key = CAST(
        REPLACE(LEFT(TRIM(o.orderDate), 10), '-', '')
        AS UNSIGNED
    )
WHERE
    NULLIF(TRIM(o.orderID), '') IS NOT NULL
    AND NULLIF(TRIM(od.productID), '') IS NOT NULL
    AND NULLIF(TRIM(o.orderDate), '') IS NOT NULL

ON DUPLICATE KEY UPDATE
    customer_key = VALUES(customer_key),
    employee_key = VALUES(employee_key),
    shipper_key = VALUES(shipper_key),
    order_date_key = VALUES(order_date_key),
    quantity = VALUES(quantity),
    unit_price = VALUES(unit_price),
    discount = VALUES(discount),
    gross_amount = VALUES(gross_amount),
    net_amount = VALUES(net_amount);
