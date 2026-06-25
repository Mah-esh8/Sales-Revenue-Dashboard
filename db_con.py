"""
db-con.py -> Database connection and query helpers.
All other files import from here. One place to manage the connection.
"""

# ------------------------------------------------------------
# Importing required modules
# ------------------------------------------------------------
import os # For reading variables 
import pandas as pd # For manipulation of data
from dotenv import load_dotenv # to get required data from .env file
from sqlalchemy import create_engine, text # For establishing connection to the  database and running queries 
from urllib.parse import quote_plus # To handle special characters 


# Reading .env file

load_dotenv()

# ---------------------------------------------------------------
# Establishing connection to the database
# ---------------------------------------------------------------

def get_engine():
    user     = os.getenv("DB_USER",  "root")
    password = quote_plus(os.getenv("DB_PASSWORD", "")) # URL Encode the password to handle special characters
    host     = os.getenv("DB_HOST", "localhost")
    db       = os.getenv("DB_NAME", "sales_db")

    return create_engine(
        f"mysql+pymysql://{user}:{password}@{host}/{db}?charset=utf8mb4",
        pool_pre_ping=True, # drops stale connections automatically
        pool_recycle=3600, # recycling connection after 1 hour

    )

engine = get_engine() # Creating  global egnine object to use across the program

# --------------------------------------------------------------------
# Establishing bridge between database and dashboard.
# --------------------------------------------------------------------

def run_query(sql: str, params: dict = None) -> pd.DataFrame: 
    # Execute a select and return a Dataframe.
    try:
        
        with engine.connect() as con: 
            return pd.read_sql(text(sql), con, params=params) 
    except Exception as e:
        print(f"Query failed : {e}")
        raise
# -----------------------------------------------------------------------
# Creating a safe and convenient way to add new record
# -----------------------------------------------------------------------
def run_insert(sql: str, params: dict) -> int:
    # Uses a transaction so the DB stays consistent on failures.

    with engine.begin() as con:
        result = con.execute(text(sql), params)
        return result.lastrowid

# -----------------------------------------------------------------------------
# Creating convenience wrappers to easily load data
# -----------------------------------------------------------------------------

"""loads data for dropdowns and selection fields  """

def get_products() -> pd.DataFrame:
    return run_query("SELECT product_id, product_name, category, unit_price FROM products ORDER BY product_name")

def get_customers() -> pd.DataFrame:
    return run_query("SELECT customer_id, customer_name, region, segment FROM customers ORDER BY customer_name")

def get_sales_reps() -> pd.DataFrame:
    return run_query("SELECT rep_id, rep_name, territory FROM sales_rep ORDER BY rep_name")

# ----------------------------------------------------------------------------------
# Diagnostic / testing 
# ----------------------------------------------------------------------------------

if __name__ == "__main__":
    try:
        df = run_query("SELECT COUNT(*) AS total_rows FROM sales")
        print(f"Connected. sales table has {df['total_rows'][0]:,} rows.")
    except Exception as e:
        print(f"Connection failed : {e}")



