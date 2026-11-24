# Northwind Data Analyst Capstone Project

## Project Overview

An end-to-end Data Analytics project built around the Northwind dataset. The project demonstrates data ingestion, ETL automation, data warehouse development, statistical analysis, and business intelligence reporting.

The goal is to transform raw transactional data into structured analytical datasets and actionable business insights.

## Business Objectives

- Analyze sales performance and revenue trends.
- Identify top-performing products and categories.
- Explore customer purchasing patterns.
- Investigate the relationship between discounts and sales quantities.
- Build a structured Data Warehouse using a Star Schema.
- Develop an interactive Power BI dashboard.

## Tools & Technologies

- **Programming:** Python
- **Data Processing:** Pandas, NumPy
- **Database:** MySQL 8.0
- **Database Connectivity:** SQLAlchemy, PyMySQL
- **ETL:** Python, SQL
- **Statistical Analysis:** SciPy, Statsmodels
- **Visualization:** Matplotlib, Seaborn
- **Environment:** Jupyter Notebook
- **Business Intelligence:** Power BI, DAX
- **Version Control:** Git, GitHub

## Project Architecture

The project consists of five main stages:

1. **Extract** – Read raw CSV files containing Northwind transactional data.
2. **Transform** – Clean, validate, and prepare data for analytical use.
3. **Load** – Load data into MySQL staging tables and the Data Warehouse.
4. **Analyze** – Perform exploratory data analysis and statistical testing.
5. **Visualize** – Present business insights through an interactive Power BI dashboard.

## ETL Pipeline Orchestration

The complete ETL workflow is orchestrated by `run_pipeline.py`.

The pipeline executes six sequential steps:

1. Database schema initialization (`stg` and `dw`).
2. Staging table creation.
3. Loading 11 raw CSV files into staging.
4. Data Warehouse initialization.
5. Dimension table loading and updating.
6. Fact table loading.

### ETL Implementation Features

- Sequential SQL script execution using `sqlparse`.
- Automated CSV ingestion into MySQL.
- Logging of execution steps and errors.
- Exception handling with detailed error logging.
- Database resource cleanup.
- Skipping date dimension generation when the calendar is already complete.

### Running the Pipeline

Install the project dependencies:

```bash
pip install -r requirements.txt
```

Configure database connection settings using environment variables in a `.env` file.

Run the complete ETL pipeline:

```bash
python run_pipeline.py
```

**Latest execution result:** The complete pipeline finished successfully, loading all
