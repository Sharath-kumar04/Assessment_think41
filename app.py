import pandas as pd
from flask import Flask, jsonify, send_from_directory
import os
from db import load_data, get_engine

# Load data from db.py
users_df, orders_df = load_data()

app = Flask(__name__, static_folder='frontend')

@app.route('/users', methods=['GET'])
def get_users():
    try:
        engine = get_engine()
        users_df = pd.read_sql("SELECT * FROM users", con=engine)
        # Convert datetime columns to string to avoid NaTType serialization errors
        if 'created_at' in users_df.columns:
            users_df['created_at'] = users_df['created_at'].astype(str)
        users = users_df.to_dict(orient='records')
        return jsonify(users)
    except Exception as e:
        print("Error in /users endpoint:", e)
        return jsonify({'error': str(e)}), 500

@app.route('/orders/stats', methods=['GET'])
def get_order_stats():
    try:
        engine = get_engine()
        orders_df = pd.read_sql("SELECT * FROM orders", con=engine)
        total_orders = int(orders_df.shape[0])
        total_returned = int(orders_df['returned_at'].notna().sum())
        total_shipped = int(orders_df['shipped_at'].notna().sum())
        total_delivered = int(orders_df['delivered_at'].notna().sum())
        stats = {
            'total_orders': total_orders,
            'total_returned': total_returned,
            'total_shipped': total_shipped,
            'total_delivered': total_delivered
        }
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/customers', methods=['GET'])
def list_customers():
    try:
        engine = get_engine()
        users_df = pd.read_sql("SELECT * FROM users", con=engine)
        orders_df = pd.read_sql("SELECT user_id, COUNT(*) as order_count FROM orders GROUP BY user_id", con=engine)
        order_count_map = dict(zip(orders_df['user_id'], orders_df['order_count']))
        if 'created_at' in users_df.columns:
            users_df['created_at'] = users_df['created_at'].astype(str)
        users_df['order_count'] = users_df['id'].map(lambda uid: int(order_count_map.get(uid, 0)))
        customers = users_df.to_dict(orient='records')
        return jsonify({'customers': customers})
    except Exception as e:
        print("Error in /customers endpoint:", e)
        return jsonify({'error': str(e)}), 500

@app.route('/customers/<int:user_id>', methods=['GET'])
def get_customer(user_id):
    try:
        engine = get_engine()
        # Use a tuple for params to avoid the "List argument must consist only of tuples or dictionaries" error
        users_df = pd.read_sql("SELECT * FROM users WHERE id = %s", con=engine, params=(user_id,))
        if users_df.empty:
            return jsonify({'error': 'Customer not found'}), 404
        # Convert datetime columns to string
        if 'created_at' in users_df.columns:
            users_df['created_at'] = users_df['created_at'].astype(str)
        user_data = users_df.iloc[0].to_dict()
        orders_df = pd.read_sql("SELECT * FROM orders WHERE user_id = %s", con=engine, params=(user_id,))
        user_data['order_count'] = orders_df.shape[0]
        return jsonify({'customer': user_data})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/orders', methods=['GET'])
def list_orders():
    try:
        engine = get_engine()
        orders_df = pd.read_sql("SELECT * FROM orders", con=engine)
        # Convert datetime columns to string
        for col in ['created_at', 'returned_at', 'shipped_at', 'delivered_at']:
            if col in orders_df.columns:
                orders_df[col] = orders_df[col].astype(str)
        orders = orders_df.to_dict(orient='records')
        return jsonify({'orders': orders})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/customers/<int:user_id>/orders', methods=['GET'])
def get_customer_orders(user_id):
    try:
        engine = get_engine()
        # Check if customer exists
        users_df = pd.read_sql("SELECT * FROM users WHERE id = %s", con=engine, params=(user_id,))
        if users_df.empty:
            return jsonify({'error': 'Customer not found'}), 404
        orders_df = pd.read_sql("SELECT * FROM orders WHERE user_id = %s", con=engine, params=(user_id,))
        # Convert datetime columns to string
        for col in ['created_at', 'returned_at', 'shipped_at', 'delivered_at']:
            if col in orders_df.columns:
                orders_df[col] = orders_df[col].astype(str)
        orders = orders_df.to_dict(orient='records')
        return jsonify({'orders': orders})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    try:
        engine = get_engine()
        # Use the correct primary key column name for the orders table
        # Replace 'id' with the actual primary key column, e.g., 'order_id' if that's the correct column
        orders_df = pd.read_sql("SELECT * FROM orders WHERE order_id = %s", con=engine, params=(order_id,))
        if orders_df.empty:
            return jsonify({'error': 'Order not found'}), 404
        # Convert datetime columns to string
        for col in ['created_at', 'returned_at', 'shipped_at', 'delivered_at']:
            if col in orders_df.columns:
                orders_df[col] = orders_df[col].astype(str)
        order_data = orders_df.iloc[0].to_dict()
        return jsonify({'order': order_data})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'customer-list.html')

# Postman Test Endpoints List

# 1. List all users
# Method: GET
# URL: http://127.0.0.1:5000/users

# 2. List all customers
# Method: GET
# URL: http://127.0.0.1:5000/customers

# 3. Get specific customer details (replace <user_id> with an actual user id)
# Method: GET
# URL: http://127.0.0.1:5000/customers/<user_id>

# 4. Get order statistics
# Method: GET
# URL: http://127.0.0.1:5000/orders/stats

# 5. List all orders
# Method: GET
# URL: http://127.0.0.1:5000/orders

# 6. Get specific order details (replace <order_id> with an actual order id)
# Method: GET
# URL: http://127.0.0.1:5000/orders/<order_id>

# 7. List all orders for a specific customer (replace <user_id> with an actual user id)
# Method: GET
# URL: http://127.0.0.1:5000/customers/<user_id>/orders

if __name__ == '__main__':
    app.run(debug=True)
