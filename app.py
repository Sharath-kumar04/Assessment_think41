import pandas as pd
import mysql.connector
from sqlalchemy import create_engine
from urllib.parse import quote_plus

# MySQL connection config
db_config = {
    'user': 'root',
    'password': 'confirm@123',
    'host': 'localhost',          # or your database host
    'database': 'e_commerce'   # use your DB name
}

# Read the CSV files
users_df = pd.read_csv("users.csv")
orders_df = pd.read_csv("orders.csv")

# Convert date columns to datetime format
users_df["created_at"] = pd.to_datetime(users_df["created_at"], utc=True, errors='coerce')
orders_df["created_at"] = pd.to_datetime(orders_df["created_at"], errors='coerce')
orders_df["returned_at"] = pd.to_datetime(orders_df["returned_at"], errors='coerce')
orders_df["shipped_at"] = pd.to_datetime(orders_df["shipped_at"], errors='coerce')
orders_df["delivered_at"] = pd.to_datetime(orders_df["delivered_at"], errors='coerce')

# Create SQLAlchemy engine (for pandas to_sql)
password_encoded = quote_plus(db_config['password'])
engine = create_engine(
    f"mysql+mysqlconnector://{db_config['user']}:{password_encoded}@{db_config['host']}/{db_config['database']}"
)

# Load data into MySQL
users_df.to_sql(name='users', con=engine, if_exists='append', index=False)
orders_df.to_sql(name='orders', con=engine, if_exists='append', index=False)

print("CSV data successfully loaded into MySQL!")
