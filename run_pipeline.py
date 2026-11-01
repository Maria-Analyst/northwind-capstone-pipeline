
from pathlib import Path
import logging
import sys
import sqlparse

PROJECT_ROOT = Path(__file__).resolve().parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.db_connector import get_engine
from src.stage_raw_data import stage_raw_data


# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)

SQL_DIR = PROJECT_ROOT / "sql"


def execute_sql_file(connection, file_name):
    """
    Execute SQL statements from a script sequentially.
    Skip date generation if the date dimension is already complete.
    """

    sql_path = SQL_DIR / file_name

    if not sql_path.exists():
        raise FileNotFoundError(
            f"SQL file not found: {sql_path}"
        )

    logger.info("Executing SQL script: %s", file_name)

    sql_content = sql_path.read_text(encoding="utf-8")
    statements = sqlparse.split(sql_content)

    for statement in statements:
        statement = statement.strip()

        if not statement:
            continue

        # Skip calendar generation if dim_date is already complete.
        if (
            file_name == "03_create_warehouse.sql"
            and statement.lower().startswith(
                "insert ignore into dim_date"
            )
        ):
            result = connection.exec_driver_sql(
                """
                SELECT
                    COUNT(*),
                    MIN(full_date),
                    MAX(full_date)
                FROM dw.dim_date
                """
            ).one()

            if (
                result[0] == 2925592
                and str(result[1]) == "1990-01-01"
                and str(result[2]) == "9999-12-31"
            ):
                logger.info(
                    "Skipping date generation: "
                    "dim_date is already complete."
                )
                continue

        connection.exec_driver_sql(
            statement.replace("%", "%%")
        )

    connection.commit()

    logger.info("Completed SQL script: %s", file_name)

def run_pipeline():
    logger.info("=" * 60)
    logger.info("NORTHWIND ETL PIPELINE STARTED")
    logger.info("=" * 60)

    engine = None

    try:
        # STEP 1: Create database schemas
        logger.info("STEP 1: Creating database schemas")

        engine = get_engine(database=None)

        with engine.connect() as connection:
            execute_sql_file(
                connection,
                "01_create_db_and_schemas.sql",
            )

        # STEP 2: Create staging tables
        logger.info("STEP 2: Creating staging tables")

        with engine.connect() as connection:
            execute_sql_file(
                connection,
                "02_create_staging.sql",
            )

        # STEP 3: Load CSV files into staging
        logger.info("STEP 3: Loading CSV files into staging")

        stage_raw_data()

        # STEP 4: Create Data Warehouse
        logger.info("STEP 4: Creating Data Warehouse")

        with engine.connect() as connection:
            execute_sql_file(
                connection,
                "03_create_warehouse.sql",
            )

            # STEP 5: Load dimensions
            logger.info("STEP 5: Loading dimension tables")

            execute_sql_file(
                connection,
                "04_upsert_dimensions.sql",
            )

            # STEP 6: Load fact table
            logger.info("STEP 6: Loading fact table")

            execute_sql_file(
                connection,
                "05_upsert_fact_sales.sql",
            )

        logger.info("=" * 60)
        logger.info("NORTHWIND ETL PIPELINE COMPLETED SUCCESSFULLY")
        logger.info("=" * 60)

    except Exception:
        logger.exception("NORTHWIND ETL PIPELINE FAILED")
        raise

    finally:
        if engine is not None:
            engine.dispose()


if __name__ == "__main__":
    run_pipeline()
