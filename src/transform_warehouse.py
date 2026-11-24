import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy import text

from config import (
    DB_HOST,
    DB_PORT,
    DB_USER,
    DB_PASSWORD,
    DB_STAGING,
    DB_WAREHOUSE
)

def get_db_engine():
    connection_url = URL.create(
        drivername="mysql+pymysql",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
        database=DB_STAGING
    )

    engine = create_engine(connection_url)

    return engine

def extract_staging_data(engine):
    tables = [
        "categories",
        "customers",
        "employee_territories",
        "employees",
        "order_details",
        "orders",
        "products",
        "regions",
        "shippers",
        "suppliers",
        "territories"
    ]

    staging_data = {}

    for table in tables:
        query = f"SELECT * FROM `{DB_STAGING}`.`{table}`"

        staging_data[table] = pd.read_sql(
            query,
            con=engine
        )

        print(f"{table}: {len(staging_data[table])} rows extracted")

    return staging_data


def transform_order_details(df):
    # Create a copy to preserve the original staging data
    df = df.copy()

    # Convert ID columns to integers
    df["orderID"] = pd.to_numeric(
        df["orderID"], errors="raise"
    ).astype("int64")

    df["productID"] = pd.to_numeric(
        df["productID"], errors="raise"
    ).astype("int64")

    # Convert numeric columns
    df["unitPrice"] = pd.to_numeric(
        df["unitPrice"], errors="raise"
    )

    df["quantity"] = pd.to_numeric(
        df["quantity"], errors="raise"
    )

    df["discount"] = pd.to_numeric(
        df["discount"], errors="raise"
    )

    # Validate quantity contains whole numbers
    if not (df["quantity"] % 1 == 0).all():
        raise ValueError("Quantity contains non-integer values")

    df["quantity"] = df["quantity"].astype("int64")

    # Data quality checks
    if (df["quantity"] <= 0).any():
        raise ValueError("Quantity must be greater than zero")

    if (df["unitPrice"] < 0).any():
        raise ValueError("Unit price cannot be negative")

    if not df["discount"].between(0, 1).all():
        raise ValueError("Discount must be between 0 and 1")

    # Calculate sales amounts
    df["gross_amount"] = (
        df["unitPrice"] * df["quantity"]
    ).round(2)

    df["net_amount"] = (
        df["gross_amount"] * (1 - df["discount"])
    ).round(2)

    return df


def transform_orders(df):
    # Create a copy to preserve the original staging data
    df = df.copy()

    # Convert ID columns to integers
    for column in ["orderID", "employeeID", "shipVia"]:
        df[column] = pd.to_numeric(
            df[column],
            errors="raise"
        ).astype("int64")

    # Convert freight to numeric
    df["freight"] = pd.to_numeric(
        df["freight"],
        errors="raise"
    )

    # Convert date columns to datetime
    date_columns = [
        "orderDate",
        "requiredDate",
        "shippedDate"
    ]

    for column in date_columns:
        df[column] = pd.to_datetime(
            df[column].replace("NULL", pd.NA),
            errors="raise"
        )
        
    # Validate unique order IDs
    if df["orderID"].duplicated().any():
        raise ValueError("Duplicate order IDs found")

    # Validate required fields
    required_columns = [
        "orderID",
        "customerID",
        "employeeID",
        "orderDate"
    ]

    if df[required_columns].isnull().any().any():
        raise ValueError("Required order fields contain NULL values")

    # Validate freight
    if (df["freight"] < 0).any():
        raise ValueError("Freight cannot be negative")

    return df


def load_fact_sales(fact_sales, engine):

    query = text("""
        INSERT INTO dw.fact_sales (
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
        VALUES (
            :order_id,
            :product_key,
            :customer_key,
            :employee_key,
            :shipper_key,
            :order_date_key,
            :quantity,
            :unit_price,
            :discount,
            :gross_amount,
            :net_amount
        )
        ON DUPLICATE KEY UPDATE
            customer_key = VALUES(customer_key),
            employee_key = VALUES(employee_key),
            shipper_key = VALUES(shipper_key),
            order_date_key = VALUES(order_date_key),
            quantity = VALUES(quantity),
            unit_price = VALUES(unit_price),
            discount = VALUES(discount),
            gross_amount = VALUES(gross_amount),
            net_amount = VALUES(net_amount)
    """)

    records = fact_sales.to_dict(orient="records")

    with engine.begin() as connection:
        connection.execute(query, records)

    print(f"{len(records)} fact records loaded")



def load_dim_category(df, engine):

    query = text("""
        INSERT INTO dw.dim_category (
            category_id,
            category_name,
            description
        )
        VALUES (
            :categoryID,
            :categoryName,
            :description
        )
        ON DUPLICATE KEY UPDATE
            category_name = VALUES(category_name),
            description = VALUES(description)
    """)

    records = df[
        ["categoryID", "categoryName", "description"]
    ].to_dict(orient="records")

    with engine.begin() as connection:
        connection.execute(query, records)

    print(f"{len(records)} categories loaded")



def load_dim_customer(df, engine):

    query = text("""
        INSERT INTO dw.dim_customer (
            customer_id,
            company_name,
            contact_name,
            contact_title,
            city,
            region,
            country
        )
        VALUES (
            :customerID,
            :companyName,
            :contactName,
            :contactTitle,
            :city,
            :region,
            :country
        )
        ON DUPLICATE KEY UPDATE
            company_name = VALUES(company_name),
            contact_name = VALUES(contact_name),
            contact_title = VALUES(contact_title),
            city = VALUES(city),
            region = VALUES(region),
            country = VALUES(country)
    """)

    records = df[
        [
            "customerID",
            "companyName",
            "contactName",
            "contactTitle",
            "city",
            "region",
            "country"
        ]
    ].to_dict(orient="records")

    with engine.begin() as connection:
        connection.execute(query, records)

    print(f"{len(records)} customers loaded")


def load_dim_employee(df, engine):

    df = df.copy()

    df["reportsTo"] = pd.to_numeric(
        df["reportsTo"].replace("NULL", pd.NA),
        errors="raise"
    ).astype("Int64")

    query = text("""
        INSERT INTO dw.dim_employee (
            employee_id,
            first_name,
            last_name,
            title,
            city,
            country,
            reports_to
        )
        VALUES (
            :employeeID,
            :firstName,
            :lastName,
            :title,
            :city,
            :country,
            :reportsTo
        )
        ON DUPLICATE KEY UPDATE
            first_name = VALUES(first_name),
            last_name = VALUES(last_name),
            title = VALUES(title),
            city = VALUES(city),
            country = VALUES(country),
            reports_to = VALUES(reports_to)
    """)

    records = df[
        [
            "employeeID",
            "firstName",
            "lastName",
            "title",
            "city",
            "country",
            "reportsTo"
        ]
    ].to_dict(orient="records")

    with engine.begin() as connection:
        connection.execute(query, records)

    print(f"{len(records)} employees loaded")



def load_dim_shipper(df, engine):

    df = df.copy()

    df["shipperID"] = pd.to_numeric(
        df["shipperID"].replace("NULL", pd.NA),
        errors="raise"
    ).astype("int64")

    query = text("""
        INSERT INTO dw.dim_shipper (
            shipper_id,
            company_name,
            phone
        )
        VALUES (
            :shipperID,
            :companyName,
            :phone
        )
        ON DUPLICATE KEY UPDATE
            company_name = VALUES(company_name),
            phone = VALUES(phone)
    """)

    records = df[
        ["shipperID", "companyName", "phone"]
    ].to_dict(orient="records")

    with engine.begin() as connection:
        connection.execute(query, records)

    print(f"{len(records)} shippers loaded")



def load_dim_product(df, engine):

    df = df.copy()

    # Convert numeric columns
    integer_columns = [
        "productID",
        "supplierID",
        "categoryID",
        "unitsInStock",
        "unitsOnOrder",
        "reorderLevel"
    ]

    for column in integer_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="raise"
        ).astype("int64")

    df["unitPrice"] = pd.to_numeric(
        df["unitPrice"],
        errors="raise"
    ).round(2)

    df["discontinued"] = pd.to_numeric(
        df["discontinued"],
        errors="raise"
    ).astype("int64")

    if not df["discontinued"].isin([0, 1]).all():
        raise ValueError("Discontinued must contain only 0 or 1")

    # Load category lookup
    category_query = text("""
        SELECT category_id, category_key
        FROM dw.dim_category
    """)

    category_dim = pd.read_sql(
        category_query,
        con=engine
    )

    # Map category_id to category_key
    df = df.merge(
        category_dim,
        left_on="categoryID",
        right_on="category_id",
        how="left",
        validate="many_to_one"
    )

    if df["category_key"].isnull().any():
        raise ValueError("Some products have no matching category")

    # Prepare INSERT query
    query = text("""
        INSERT INTO dw.dim_product (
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
        VALUES (
            :productID,
            :productName,
            :category_key,
            :supplierID,
            :quantityPerUnit,
            :unitPrice,
            :unitsInStock,
            :unitsOnOrder,
            :reorderLevel,
            :discontinued
        )
        ON DUPLICATE KEY UPDATE
            product_name = VALUES(product_name),
            category_key = VALUES(category_key),
            supplier_id = VALUES(supplier_id),
            quantity_per_unit = VALUES(quantity_per_unit),
            unit_price = VALUES(unit_price),
            units_in_stock = VALUES(units_in_stock),
            units_on_order = VALUES(units_on_order),
            reorder_level = VALUES(reorder_level),
            discontinued = VALUES(discontinued)
    """)

    records = df[
        [
            "productID",
            "productName",
            "category_key",
            "supplierID",
            "quantityPerUnit",
            "unitPrice",
            "unitsInStock",
            "unitsOnOrder",
            "reorderLevel",
            "discontinued"
        ]
    ].to_dict(orient="records")

    with engine.begin() as connection:
        connection.execute(query, records)

    print(f"{len(records)} products loaded")



def run_etl():

    print("=" * 50)
    print("STARTING NORTHWIND ETL PIPELINE")
    print("=" * 50)

    # 1. Create database engine
    engine = get_db_engine()

    # 2. Extract staging data
    print("\nSTEP 1: EXTRACT")
    staging_data = extract_staging_data(engine)

    # 3. Load dimensions
    print("\nSTEP 2: LOAD DIMENSIONS")

    load_dim_category(staging_data["categories"], engine)

    load_dim_customer(staging_data["customers"], engine)

    load_dim_employee(staging_data["employees"], engine)

    load_dim_shipper(staging_data["shippers"], engine)

    load_dim_product(staging_data["products"], engine)

    # 4. Transform sales data
    print("\nSTEP 3: TRANSFORM FACT DATA")

    transformed_order_details = transform_order_details(
        staging_data["order_details"]
    )

    transformed_orders = transform_orders(
        staging_data["orders"]
    )

    sales_data = transformed_order_details.merge(
        transformed_orders,
        on="orderID",
        how="left",
        validate="many_to_one"
    )

    # 5. Load dimension lookup tables
    customer_dim = pd.read_sql(
        "SELECT customer_id, customer_key FROM dw.dim_customer",
        con=engine
    )

    employee_dim = pd.read_sql(
        "SELECT employee_id, employee_key FROM dw.dim_employee",
        con=engine
    )

    product_dim = pd.read_sql(
        "SELECT product_id, product_key FROM dw.dim_product",
        con=engine
    )

    shipper_dim = pd.read_sql(
        "SELECT shipper_id, shipper_key FROM dw.dim_shipper",
        con=engine
    )

    date_dim = pd.read_sql(
        "SELECT date_key, full_date FROM dw.dim_date",
        con=engine
    )

    # 6. Merge surrogate keys
    sales_data = sales_data.merge(
        customer_dim,
        left_on="customerID",
        right_on="customer_id",
        how="left",
        validate="many_to_one"
    )

    sales_data = sales_data.merge(
        employee_dim,
        left_on="employeeID",
        right_on="employee_id",
        how="left",
        validate="many_to_one"
    )

    sales_data = sales_data.merge(
        product_dim,
        left_on="productID",
        right_on="product_id",
        how="left",
        validate="many_to_one"
    )

    sales_data = sales_data.merge(
        shipper_dim,
        left_on="shipVia",
        right_on="shipper_id",
        how="left",
        validate="many_to_one"
    )

    # 7. Create order date key
    sales_data["order_date_key"] = (
        sales_data["orderDate"]
        .dt.strftime("%Y%m%d")
        .astype("int64")
    )

    # 8. Build fact_sales
    fact_sales = sales_data[
        [
            "orderID",
            "product_key",
            "customer_key",
            "employee_key",
            "shipper_key",
            "order_date_key",
            "quantity",
            "unitPrice",
            "discount",
            "gross_amount",
            "net_amount"
        ]
    ].copy()

    fact_sales.columns = [
        "order_id",
        "product_key",
        "customer_key",
        "employee_key",
        "shipper_key",
        "order_date_key",
        "quantity",
        "unit_price",
        "discount",
        "gross_amount",
        "net_amount"
    ]

    # 9. Validate fact data
    if fact_sales.isnull().any().any():
        raise ValueError("Fact sales contains NULL values")

    if fact_sales.duplicated(
        subset=["order_id", "product_key"]
    ).any():
        raise ValueError("Duplicate order-product combinations found")

    # 10. Load fact table
    print("\nSTEP 4: LOAD FACT TABLE")

    load_fact_sales(fact_sales, engine)

    print("\n" + "=" * 50)
    print("NORTHWIND ETL PIPELINE COMPLETED")
    print(f"Fact records processed: {len(fact_sales)}")
    print("=" * 50)

    return fact_sales
