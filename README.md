# Northwind Data Analyst Capstone Project

## Project Overview

This project demonstrates an end-to-end data analytics workflow using the Northwind dataset. The goal is to transform raw business data into meaningful insights through data engineering, SQL analysis, statistical analysis, and interactive Power BI dashboards.

The project covers the complete analytical process — from data extraction and transformation to business reporting and insights.

## Business Objectives

- Analyze sales performance and business trends.
- Evaluate product and category performance.
- Understand customer purchasing patterns.
- Explore the relationship between discounts and sales quantities.
- Build an analytical data warehouse.
- Develop an interactive dashboard to support data-driven decision-making.

## Tools & Technologies

| Tool | Purpose |
|---|---|
| Python | Data processing and statistical analysis |
| pandas | Data manipulation and transformation |
| SQL | Data extraction, transformation, and querying |
| MySQL | Data warehouse and database management |
| SQLAlchemy | Database connectivity |
| SciPy | Statistical testing |
| statsmodels | Regression analysis |
| Power BI | Interactive dashboards and visualization |
| DAX | Business metrics and calculations |
| Git & GitHub | Version control and project documentation |

## Project Architecture

The project follows an ETL-based analytical workflow:

1. **Extract** — Load source Northwind data.
2. **Transform** — Clean, validate, and prepare the data.
3. **Load** — Store processed data in a MySQL data warehouse.
4. **Analyze** — Perform SQL queries and statistical analysis.
5. **Visualize** — Build interactive Power BI reports.

## Data Warehouse

A dimensional data model was developed using a Star Schema approach.

**Dimension tables:**
- `dim_customer`
- `dim_employee`
- `dim_category`
- `dim_product`
- `dim_shipper`
- `dim_date`

**Fact table:**
- `fact_sales`

The warehouse contains 2,155 sales fact records and supports analytical reporting across customers, products, categories, employees, and dates.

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

Report file: `reports/northwind_executive_dashboard.pbix`

## Repository Structure

```text
northwind-capstone-pipeline/
│
├── data/
│
├── notebooks/
│   └── statistical_analysis.ipynb
│
├── reports/
│   └── northwind_executive_dashboard.pbix
│
├── sql/
│
├── src/
│
├── .gitignore
├── README.md
├── requirements.txt
└── run_pipeline.py
```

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
- Power BI Dashboard Development
- DAX Measures
- Data Visualization
- Git and GitHub

## Project Outcome

This capstone project demonstrates the ability to build an end-to-end analytics solution, work with relational databases, perform statistical analysis, and communicate business performance through interactive dashboards.

---

**Author:** Maria  
**Project:** Northwind Data Analyst Capstone
