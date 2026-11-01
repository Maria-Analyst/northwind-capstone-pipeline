USE stg;

CREATE TABLE IF NOT EXISTS categories (
    categoryID TEXT,
    categoryName TEXT,
    description TEXT,
    picture TEXT
);

CREATE TABLE IF NOT EXISTS customers (
    customerID TEXT,
    companyName TEXT,
    contactName TEXT,
    contactTitle TEXT,
    address TEXT,
    city TEXT,
    region TEXT,
    postalCode TEXT,
    country TEXT,
    phone TEXT,
    fax TEXT
);

CREATE TABLE IF NOT EXISTS employee_territories (
    employeeID TEXT,
    territoryID TEXT
);

CREATE TABLE IF NOT EXISTS employees (
    employeeID TEXT,
    lastName TEXT,
    firstName TEXT,
    title TEXT,
    titleOfCourtesy TEXT,
    birthDate TEXT,
    hireDate TEXT,
    address TEXT,
    city TEXT,
    region TEXT,
    postalCode TEXT,
    country TEXT,
    homePhone TEXT,
    extension TEXT,
    photo TEXT,
    notes TEXT,
    reportsTo TEXT,
    photoPath TEXT
);

CREATE TABLE IF NOT EXISTS order_details (
    orderID TEXT,
    productID TEXT,
    unitPrice TEXT,
    quantity TEXT,
    discount TEXT
);

CREATE TABLE IF NOT EXISTS orders (
    orderID TEXT,
    customerID TEXT,
    employeeID TEXT,
    orderDate TEXT,
    requiredDate TEXT,
    shippedDate TEXT,
    shipVia TEXT,
    freight TEXT,
    shipName TEXT,
    shipAddress TEXT,
    shipCity TEXT,
    shipRegion TEXT,
    shipPostalCode TEXT,
    shipCountry TEXT
);

CREATE TABLE IF NOT EXISTS products (
    productID TEXT,
    productName TEXT,
    supplierID TEXT,
    categoryID TEXT,
    quantityPerUnit TEXT,
    unitPrice TEXT,
    unitsInStock TEXT,
    unitsOnOrder TEXT,
    reorderLevel TEXT,
    discontinued TEXT
);

CREATE TABLE IF NOT EXISTS regions (
    regionID TEXT,
    regionDescription TEXT
);

CREATE TABLE IF NOT EXISTS shippers (
    shipperID TEXT,
    companyName TEXT,
    phone TEXT
);

CREATE TABLE IF NOT EXISTS suppliers (
    supplierID TEXT,
    companyName TEXT,
    contactName TEXT,
    contactTitle TEXT,
    address TEXT,
    city TEXT,
    region TEXT,
    postalCode TEXT,
    country TEXT,
    phone TEXT,
    fax TEXT,
    homePage TEXT
);

CREATE TABLE IF NOT EXISTS territories (
    territoryID TEXT,
    territoryDescription TEXT,
    regionID TEXT
);
