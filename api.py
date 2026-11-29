import os
from dotenv import load_dotenv
import sqlite3
import pandas as pd
from flask import Flask, jsonify, request

load_dotenv()
API_KEY = os.getenv("API_KEY")

app = Flask(__name__)

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

@app.route("/sales-by-country")
def sales_by_country():
    user_key = request.headers.get("X-API-Key")
    if not API_KEY or not user_key or user_key != API_KEY: 
        return jsonify({"error": "cle API invalide"}), 401
    conn = sqlite3.connect("bookworld_final.db")
    df = pd.read_sql("SELECT * FROM sales_by_country", conn)
    conn.close()
    return jsonify(df.to_dict(orient="records"))

@app.route("/sales-by-country/<country_code>")
def sales_one_country(country_code):
    user_key = request.headers.get("X-API-Key")
    if not API_KEY or not user_key or user_key != API_KEY:
        return jsonify({"error": "cle API invalide"}), 401
    conn = sqlite3.connect("bookworld_final.db")
    country_code = country_code.upper()
    df = pd.read_sql("SELECT * FROM sales_by_country WHERE country_code = ?", conn, params=[country_code])
    conn.close()
    if df.empty:
        return jsonify({"error": "pays introuvable"}), 404
    return jsonify(df.to_dict(orient="records"))

if __name__ == "__main__":
    app.run(debug=True)