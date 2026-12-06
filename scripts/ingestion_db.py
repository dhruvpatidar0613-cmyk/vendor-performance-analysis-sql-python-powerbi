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
os.makedirs('logs', exist_ok=True)
logging.basicConfig(
    filename='logs/ingestion_db.log',
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filemode='a',
    force=True
)

data_path = '/Users/apple/Downloads/data'

# 3. Database Engine 
load_dotenv('mysql.env')
password = quote_plus(os.getenv('MYSQL_PASSWORD'))

engine = create_engine(
    f'mysql+pymysql://root:{password}@localhost:3306/vendor_performance2'
)

print('MYSQL connection ready')

with engine.connect() as conn:
    print('Connection test:', conn.execute(text('select 1')).fetchone())


# 4. Ingest Dataframe into Database function
def ingest_db(df, table_name, engine):
    '''This function will ingest dataframe in database Table'''
    df.to_sql(table_name, con = engine, if_exists = 'replace', index = False) 


# 5. Load Raw Data and Ingest into Database
def load_raw_data():
    '''This function will load the CSVs in Dataframe and ingest in db'''
    start = time.time()
    for file in os.listdir(data_path):
        if file.endswith('.csv'):
            df = pd.read_csv(os.path.join(data_path, file))
            logging.info(f'INSERTING {file} in db')
            ingest_db(df, file[:-4], engine)
    end = time.time()
    total_time = (end - start)/60
    logging.info('-----------Ingestion complete----------')
    logging.info(f'\nTotal Time Taken: {total_time} minutes')    

# 6. Main Execution
if __name__ == '__main__':
    load_raw_data()
