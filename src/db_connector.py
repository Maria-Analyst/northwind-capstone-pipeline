
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from src.config import (
    DB_HOST,
    DB_PORT,
    DB_USER,
    DB_PASSWORD,
    DB_STAGING,
)


def get_engine(database=DB_STAGING):
    connection_url = URL.create(
        drivername="mysql+pymysql",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
        database=database,
        query={"charset": "utf8mb4"},
    )

    return create_engine(
        connection_url,
        pool_pre_ping=True,
    )


if __name__ == "__main__":
    engine = get_engine()

    with engine.connect() as connection:
        result = connection.execute(text("SELECT VERSION()"))
        print("MySQL version:", result.scalar())

    engine.dispose()
    print("Connection successful!")
