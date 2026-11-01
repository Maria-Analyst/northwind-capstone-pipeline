
from pathlib import Path

import pandas as pd
from sqlalchemy import Text, inspect

from src.db_connector import get_engine


def stage_raw_data():
    # Path to the folder containing the source CSV files
    project_root = Path(__file__).resolve().parent.parent
    data_dir = project_root / "data" / "raw"

    if not data_dir.exists():
        raise FileNotFoundError(f"Folder not found: {data_dir}")

    csv_files = sorted(data_dir.glob("*.csv"))

    if not csv_files:
        raise FileNotFoundError(f"CSV files not found: {data_dir}")

    engine = get_engine("stg")

    try:
        inspector = inspect(engine)
        existing_tables = set(inspector.get_table_names())

        for file in csv_files:
            table_name = file.stem

            # Read CSV values as text, preserving empty lines
            df = pd.read_csv(
                file,
                dtype=str,
                keep_default_na=False,
                na_filter=False,
            )

            # A re-run replaces the contents of the table.
            # with up-to-date data from the CSV, rather than adding duplicates.
            df.to_sql(
                name=table_name,
                con=engine,
                if_exists="replace" if table_name in existing_tables else "fail",
                index=False,
                chunksize=500,
                dtype={column: Text() for column in df.columns},
            )

            print(f"OK: {table_name} — {len(df)} строк")

        print(
            f"\nЗагрузка завершена. "
            f"Обработано CSV-файлов: {len(csv_files)}"
        )

    finally:
        engine.dispose()


if __name__ == "__main__":
    stage_raw_data()
