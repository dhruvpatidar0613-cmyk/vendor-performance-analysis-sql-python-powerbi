"""Automated SQL transformation ETL/ELT pipeline using CTEs to build an analytics-ready vendor summary table."""
# 1. Import Libraries
import os
import time
import logging
import numpy as np
import pandas as pd
from dotenv import load_dotenv
from urllib.parse import quote_plus
from sqlalchemy import create_engine

# 2. Setup Logging
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename="logs/get_vendor_summary.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filemode="a",
    force=True,
)

# 3. Database Engine
load_dotenv("mysql.env")
password = quote_plus(os.getenv("MYSQL_PASSWORD", ""))
engine = create_engine(
    f"mysql+pymysql://root:{password}@localhost:3306/vendor_performance2"
)

# 4. Create Vendor Summary with CTEs and Aggregations
def create_vendor_summary(engine):
    """Aggregate raw tables into a unified vendor summary."""
    final_query = """
    WITH PurchaseSummary AS (
        SELECT
            p.VendorNumber, p.VendorName, p.Brand, p.Description,
            p.PurchasePrice, pp.Price AS ActualPrice, pp.Volume,
            ROUND(SUM(p.Quantity), 2) AS TotalPurchaseQuantity,
            ROUND(SUM(p.Dollars), 2) AS TotalPurchaseDollars
        FROM purchases AS p
        JOIN purchase_prices AS pp ON p.Brand = pp.Brand
        WHERE p.PurchasePrice > 0
        GROUP BY p.VendorNumber, p.VendorName, p.Brand, p.Description,
                 p.PurchasePrice, pp.Price, pp.Volume
    ),
    SalesSummary AS (
        SELECT
            VendorNo, Brand,
            ROUND(SUM(SalesQuantity), 2) AS TotalSalesQuantity,
            ROUND(SUM(SalesDollars), 2) AS TotalSalesDollars,
            ROUND(SUM(ExciseTax), 2) AS TotalExciseTax
        FROM sales
        GROUP BY VendorNo, Brand
    ),
    FreightSummary AS (
        SELECT VendorNumber, ROUND(SUM(Freight), 2) AS FreightCost
        FROM vendor_invoice
        GROUP BY VendorNumber
    )
    SELECT
        ps.*,
        ss.TotalSalesQuantity,
        ss.TotalSalesDollars, ss.TotalExciseTax,
        fs.FreightCost
    FROM PurchaseSummary AS ps
    LEFT JOIN SalesSummary AS ss
        ON ps.VendorNumber = ss.VendorNo AND ps.Brand = ss.Brand
    LEFT JOIN FreightSummary AS fs
        ON ps.VendorNumber = fs.VendorNumber
    ORDER BY ps.TotalPurchaseDollars DESC
    """
    return pd.read_sql(final_query, engine)

# 5. Clean Data and Compute Ratios
def clean_data(df):
    """This function will clean the data: fill nulls, add calculated columns, and remove inf values."""

    # Changing data type to float
    df["Volume"] = df["Volume"].astype(float)

    # Filling null values with 0
    df = df.fillna(0)

    # Removing spaces from categorical columns
    df["VendorName"] = df["VendorName"].astype(str).str.strip()
    df["Description"] = df["Description"].astype(str).str.strip()

    # Creating new columns for better analysis
    df["GrossProfit"] = round(df["TotalSalesDollars"] - df["TotalPurchaseDollars"], 2)
    df["ProfitMargin"] = round(df["GrossProfit"] / df["TotalSalesDollars"] * 100, 2)
    df["StockTurnOver"] = round(df["TotalSalesQuantity"] / df["TotalPurchaseQuantity"], 2)
    df["SalesToPurchaseRatio"] = round(df["TotalSalesDollars"] / df["TotalPurchaseDollars"], 2)

    # Replacing inf values with 0
    df = df.replace([np.inf, -np.inf], 0).fillna(0)

    return df

# 6. Create Target Table with Optimized Data Types
def create_table(engine):
    """Drop and recreate the target schema with optimized data types."""
    raw_conn = engine.raw_connection()
    cursor = raw_conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS vendor_sales_summary")
    cursor.execute("""
    CREATE TABLE vendor_sales_summary (
        VendorNumber INT,
        VendorName VARCHAR(100),
        Brand INT,
        Description VARCHAR(150),
        PurchasePrice DECIMAL(10,2),
        ActualPrice DECIMAL(10,2),
        Volume DECIMAL(10,2),
        TotalPurchaseQuantity BIGINT,
        TotalPurchaseDollars DECIMAL(15,2),
        TotalSalesQuantity BIGINT,
        TotalSalesDollars DECIMAL(15,2),
        TotalExciseTax DECIMAL(15,2),
        FreightCost DECIMAL(15,2),
        GrossProfit DECIMAL(15,2),
        ProfitMargin DECIMAL(15,4),
        StockTurnOver DECIMAL(15,4),
        SalesToPurchaseRatio DECIMAL(15,4),
        PRIMARY KEY (VendorNumber, Brand)
    )
    """)
    raw_conn.commit()
    cursor.close()
    raw_conn.close()

# 7. Ingest DataFrame into Database function
def ingest_db(df, table_name, engine):
    """Append the processed DataFrame into the MySQL table."""
    df.to_sql(table_name, con=engine, if_exists="append", index=False)

# 8. Main Execution
if __name__ == "__main__":
    start = time.time()

    logging.info("Starting ETL pipeline...")
    print("Running aggregation query across raw tables to create vendor summary...")
    summary_df = create_vendor_summary(engine)
    logging.info(summary_df.head())

    logging.info("Cleaning data and computing ratios...")
    clean_df = clean_data(summary_df)
    logging.info(clean_df.head())

    logging.info("Creating target MySQL table...")
    create_table(engine)

    logging.info("Loading cleaned vendor summary into MySQL...")
    ingest_db(clean_df, "vendor_sales_summary", engine)

    end = time.time()
    total_time = (end - start) / 60

    logging.info(f"ETL pipeline completed in {round(total_time, 2)} minutes.")
    print(f"Done. Successfully saved {len(clean_df)} rows in {round(total_time, 2)} minutes.")