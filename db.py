import pandas as pd
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus

# MySQL connection config
db_config = {
    'user': 'root',
    'password': 'confirm@123',
    'host': 'localhost',
    'database': 'e_commerce'
}

def get_engine():
    password_encoded = quote_plus(db_config['password'])
    engine = create_engine(
        f"mysql+mysqlconnector://{db_config['user']}:{password_encoded}@{db_config['host']}/{db_config['database']}"
    )
    return engine

def load_data():
    users_df = pd.read_csv("users.csv")
    orders_df = pd.read_csv("orders.csv")

    users_df["created_at"] = pd.to_datetime(users_df["created_at"], utc=True, errors='coerce')
    orders_df["created_at"] = pd.to_datetime(orders_df["created_at"], errors='coerce')
    orders_df["returned_at"] = pd.to_datetime(orders_df["returned_at"], errors='coerce')
    orders_df["shipped_at"] = pd.to_datetime(orders_df["shipped_at"], errors='coerce')
    orders_df["delivered_at"] = pd.to_datetime(orders_df["delivered_at"], errors='coerce')

    engine = get_engine()
    with engine.connect() as conn:
        users_count = conn.execute(text("SELECT COUNT(*) FROM users")).scalar()
        orders_count = conn.execute(text("SELECT COUNT(*) FROM orders")).scalar()
        if users_count == 0:
            users_df.to_sql(name='users', con=engine, if_exists='append', index=False)
        if orders_count == 0:
            orders_df.to_sql(name='orders', con=engine, if_exists='append', index=False)

    print("CSV data successfully loaded into MySQL!")
    return users_df, orders_df
