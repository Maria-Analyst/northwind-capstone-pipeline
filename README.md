# Northwind Data Analyst Capstone Project

## Project Overview

This project demonstrates an end-to-end data analytics solution using the Northwind dataset.

The goal is to transform raw business data into meaningful business insights through data engineering, SQL analysis, statistical analysis, and interactive Power BI dashboards.

The project covers the complete analytical workflow — from data extraction and transformation to data warehousing, statistical investigation, and business reporting.

## Business Objectives

- Analyze sales performance and business trends.
- Evaluate product and category performance.
- Understand customer purchasing patterns.
- Investigate the relationship between discounts and sales quantities.
- Design and implement an analytical data warehouse.
- Perform statistical analysis and regression modeling.
- Develop interactive dashboards to support data-driven decision-making.

## Tools & Technologies

| Tool | Purpose |
|---|---|
| Python | Data processing and statistical analysis |
| pandas | Data manipulation and transformation |
| SQL | Data extraction, transformation, and querying |
| MySQL 8 | Staging database and data warehouse |
| SQLAlchemy | Database connectivity |
| Jupyter Notebook | Data exploration and analysis |
| SciPy | Statistical testing |
| statsmodels | Regression analysis |
| Power BI | Interactive dashboards and visualization |
| DAX | Business metrics and calculations |
| Git & GitHub | Version control and documentation |

## Project Architecture

The project follows an end-to-end analytical workflow:

1. **Extract** — Retrieve source data from the staging database.
2. **Transform** — Clean data, validate data types, apply quality checks, and calculate sales metrics.
3. **Load** — Load dimension and fact tables into the MySQL data warehouse.
4. **Analyze** — Perform SQL queries, exploratory analysis, and statistical modeling.
5. **Visualize** — Build interactive Power BI dashboards to communicate business insights.

## ETL Pipeline

The ETL pipeline was developed in Python using pandas and SQLAlchemy.

### Extract
- Extract data from 11 staging tables.
- Retrieve source data from the `stg` schema.

### Transform
- Convert source columns into appropriate data types.
- Validate quantities, prices, discounts, and order dates.
- Handle missing date values.
- Calculate gross and net sales amounts.
- Map business identifiers to warehouse surrogate keys.

### Load
- Load dimension tables into the `dw` schema.
- Populate the sales fact table.
- Implement idempotent loading using MySQL `ON DUPLICATE KEY UPDATE`.

### Data Quality and Validation

The pipeline includes checks for:

- Duplicate order IDs.
- Duplicate order-product combinations.
- Invalid quantities and prices.
- Discount values outside the valid range.
- Missing required fields.
- Missing dimension key relationships.

### ETL Results

| Metric | Result |
|---|---:|
| Source staging tables | 11 |
| Categories | 8 |
| Customers | 91 |
| Employees | 9 |
| Products | 77 |
| Shippers | 3 |
| Sales fact records | 2,155 |
| Total quantity sold | 51,317 |
| Gross revenue | 1,354,458.59 |
| Net revenue | 1,265,793.00 |

The pipeline was successfully executed multiple times. The fact table retained 2,155 records after repeated execution, confirming idempotent loading.

## Data Warehouse

A dimensional data model was designed using the **Star Schema** approach.

### Dimension Tables

- `dim_customer`
- `dim_employee`
- `dim_category`
- `dim_product`
- `dim_shipper`
- `dim_date`

### Fact Table

- `fact_sales`

The fact table contains 2,155 sales records and supports analytical reporting across customers, products, categories, employees, shippers, and dates.

## Statistical Analysis

Statistical analysis was performed in Python using Jupyter Notebook.

The analysis included:

- Correlation analysis.
- Comparison of quantities for discounted and non-discounted sales.
- Linear regression.
- Robust standard errors (HC3).
- Cook's Distance for influential observations.
- Customer-clustered regression.
- Weighted discount analysis.
- Quadratic regression testing.

Notebook: `notebooks/statistical_analysis.ipynb`

## Power BI Dashboard

An interactive executive dashboard was developed to monitor business performance.

The report includes:

- Total Net Sales.
- Total Orders.
- Profit Margin.
- Year-over-Year Growth.
- Monthly Net Sales Trends.
- Sales by Category.
- Top Products.
- Daily Sales and Order Trends.
- Interactive filters and category drill-through analysis.

Report: `reports/northwind_executive_dashboard.pbix`

northwind-capstone-pipeline/
│
├── data/
│   └── raw/                  # Source CSV files
│
├── notebooks/
│   ├── northwind_warehouse_etl.ipynb
│   └── statistical_analysis.ipynb
│
├── reports/
│   └── northwind_executive_dashboard.pbix
│
├── sql/
│   ├── 01_create_db_and_schemas.sql
│   ├── 02_create_staging.sql
│   ├── 03_create_warehouse.sql
│   ├── 04_upsert_dimensions.sql
│   └── 05_upsert_fact_sales.sql
│
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── db_connector.py
│   ├── stage_raw_data.py
│   └── transform_warehouse.py
│
├── run_pipeline.py
├── requirements.txt
├── .gitignore
└── README.md

## Key Skills Demonstrated

- Data Cleaning and Transformation
- ETL Pipeline Development
- SQL and MySQL
- Data Warehouse Design
- Star Schema Modeling
- Exploratory Data Analysis (EDA)
- Statistical Hypothesis Testing
- Regression Analysis
- Python Data Analysis
- Database Integration
- Data Quality Validation
- Power BI Dashboard Development
- DAX Measures
- Data Visualization
- Git and GitHub

## Project Outcome

This capstone project demonstrates the ability to build an end-to-end analytics solution, develop a repeatable ETL pipeline, design a dimensional data warehouse, perform statistical analysis, and communicate business performance through interactive dashboards.



---


### ETL Pipeline Orchestration

The ETL process is orchestrated by `run_pipeline.py`, which executes the complete workflow in a predefined sequence.

**Pipeline execution steps:**

1. **Database Initialization** – Creates the staging (`stg`) and data warehouse (`dw`) schemas.
2. **Staging Preparation** – Creates staging tables using SQL scripts.
3. **Raw Data Ingestion** – Loads 11 source CSV files from `data/raw/` into the staging database.
4. **Data Warehouse Initialization** – Creates the warehouse schema, dimension tables, fact table, and date dimension.
5. **Dimension Loading** – Loads and updates dimension tables using SQL upsert operations.
6. **Fact Loading** – Populates the `fact_sales` fact table.

**Additional implementation features:**
- Sequential SQL script execution using `sqlparse`.
- Logging of pipeline execution steps and errors.
- Automatic skipping of date generation when the date dimension is already complete.
- Exception handling with detailed error logging.
- Database engine disposal to ensure proper resource cleanup.

**Run the complete pipeline:**

```bash
python run_pipeline.py
```



**Author:** Maria  
**Project:** Northwind Data Analyst Capstone
