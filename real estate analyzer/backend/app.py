from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import pandas as pd
from sklearn.linear_model import LinearRegression

app = Flask(__name__)
CORS(app)

def get_db_connection():
    conn = sqlite3.connect('database.db', check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

# INIT DB
@app.route('/init-db')
def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS properties (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            location TEXT,
            price INTEGER,
            size INTEGER,
            bhk INTEGER
        )
    ''')
    conn.commit()
    conn.close()
    return jsonify({"message": "DB initialized"})

# ADD PROPERTY
@app.route('/add-property', methods=['POST'])
def add_property():
    data = request.json
    conn = get_db_connection()
    conn.execute(
        'INSERT INTO properties (location, price, size, bhk) VALUES (?, ?, ?, ?)',
        (data['location'], data['price'], data['size'], data['bhk'])
    )
    conn.commit()
    conn.close()
    return jsonify({"message": "Added"})

# GET PROPERTIES
@app.route('/properties')
def get_properties():
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM properties ORDER BY id DESC').fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])

# DELETE
@app.route('/delete-property/<int:id>', methods=['DELETE'])
def delete_property(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM properties WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Deleted"})

# BULK ADD
@app.route('/bulk-add', methods=['POST'])
def bulk_add():
    data = request.json
    conn = get_db_connection()
    for item in data:
        conn.execute(
            'INSERT INTO properties (location, price, size, bhk) VALUES (?, ?, ?, ?)',
            (item['location'], item['price'], item['size'], item['bhk'])
        )
    conn.commit()
    conn.close()
    return jsonify({"message": "Bulk added"})

# ANALYTICS + INSIGHTS
@app.route('/analytics', methods=['GET'])
def analytics():
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM properties').fetchall()
    conn.close()

    if len(rows) == 0:
        return jsonify({"error": "No data"})

    df = pd.DataFrame(rows, columns=rows[0].keys())

    df['price_per_sqft'] = df['price'] / df['size']

    avg_price_location = df.groupby('location')['price'].mean().to_dict()
    avg_price_sqft = df['price_per_sqft'].mean()
    distribution = df['location'].value_counts().to_dict()

    # INSIGHTS
    max_loc = max(avg_price_location, key=avg_price_location.get)
    min_loc = min(avg_price_location, key=avg_price_location.get)

    return jsonify({
        "avg_price_location": avg_price_location,
        "avg_price_sqft": round(float(avg_price_sqft), 2),
        "distribution": distribution,
        "most_expensive": max_loc,
        "cheapest": min_loc
    })

# ML PREDICTION
@app.route('/predict', methods=['POST'])
def predict_price():
    data = request.json
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM properties').fetchall()
    conn.close()

    if len(rows) < 2:
        return jsonify({"error": "Not enough data"})

    df = pd.DataFrame(rows, columns=rows[0].keys())

    X = df[['size', 'bhk']]
    y = df['price']

    model = LinearRegression()
    model.fit(X, y)

    prediction = model.predict([[data['size'], data['bhk']]])[0]

    return jsonify({"predicted_price": round(float(prediction), 2)})

if __name__ == '__main__':
    app.run(debug=True)