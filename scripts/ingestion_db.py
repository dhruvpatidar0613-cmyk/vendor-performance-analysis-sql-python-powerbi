"""Automated ETL/ELT ingestion pipeline for loading raw CSV datasets into the MySQL database."""

# 1. Import Libraries
import os
import time
import logging
import pandas as pd
from dotenv import load_dotenv
from urllib.parse import quote_plus
from sqlalchemy import create_engine, text

# 2. Setup Logging
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename="logs/ingestion_db.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filemode="a",
    force=True,
)

data_path = "/Users/apple/Downloads/data"

# 3. Database Engine
load_dotenv("mysql.env")
raw_password = os.getenv("MYSQL_PASSWORD")
if not raw_password:
    raise ValueError("MYSQL_PASSWORD is not set in mysql.env")

password = quote_plus(raw_password)
engine = create_engine(
    f"mysql+pymysql://root:{password}@localhost:3306/vendor_performance2"
)

logging.info("MYSQL connection ready")
print("MYSQL connection ready")

with engine.connect() as conn:
    print("Connection test:", conn.execute(text("SELECT 1")).fetchone())


# 4. Ingest DataFrame into Database Function
def ingest_db(df, table_name, engine, if_exists="replace", chunksize=10000):
    """Ingests a DataFrame into the target MySQL table."""
    df.to_sql(
        table_name,
        con=engine,
        if_exists=if_exists,
        index=False,
        chunksize=chunksize,
    )


# 5. Post-Load Reconciliation Check
def reconcile_table(table_name: str, expected_rows: int) -> None:
    """Verify MySQL table row count matches the source CSV DataFrame row count."""
    with engine.connect() as conn:
        actual_rows = int(
            conn.execute(text(f"SELECT COUNT(*) FROM `{table_name}`")).scalar_one()
        )

    diff = actual_rows - expected_rows
    logging.info(
        f"Reconcile [{table_name}]: expected={expected_rows:,} | actual_db={actual_rows:,} | diff={diff:+,}"
    )
    assert expected_rows > 0, f"Source CSV for table '{table_name}' has 0 rows!"
    assert actual_rows == expected_rows, (
        f"Ingestion reconciliation failed for '{table_name}'! Expected={expected_rows:,}, Actual={actual_rows:,}, Diff={diff:+,}"
    )
    logging.info(f"Reconciliation PASSED for '{table_name}': {actual_rows:,} rows verified.")
    print(f"Reconciliation PASSED [{table_name}]: {actual_rows:,} rows")


# 6. Load Raw Data and Ingest into Database
def load_raw_data():
    """Loads CSVs into DataFrames, ingests them into MySQL, and reconciles row counts."""
    start = time.time()
    csv_files = sorted(f for f in os.listdir(data_path) if f.endswith(".csv"))

    for file in csv_files:
        table_name = file[:-4]
        file_start = time.time()

        df = pd.read_csv(os.path.join(data_path, file))
        logging.info(f"INSERTING {file} ({len(df):,} rows) into table '{table_name}'...")
        print(f"\nIngesting {file} -> {table_name} ({len(df):,} rows)...")

        ingest_db(df, table_name, engine, if_exists="replace", chunksize=10000)
        reconcile_table(table_name, len(df))

        file_elapsed = (time.time() - file_start) / 60
        logging.info(f"Finished {table_name} in {file_elapsed:.2f} minutes.")

    end = time.time()
    total_time = (end - start) / 60
    logging.info("-----------Ingestion & reconciliation complete----------")
    logging.info(f"Total Time Taken: {total_time:.2f} minutes")
    print(f"\nDone! All {len(csv_files)} CSV files ingested and verified in {total_time:.2f} minutes.")


# 7. Main Execution
if __name__ == "__main__":
    load_raw_data()