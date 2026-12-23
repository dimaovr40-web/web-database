import os
import time

import psycopg
from flask import Flask, jsonify
from psycopg.rows import dict_row

app = Flask(__name__)

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "port": os.getenv("DB_PORT", "5432"),
    "dbname": os.getenv("DB_NAME", "users_db"),
    "user": os.getenv("DB_USER", "appuser"),
    "password": os.getenv("DB_PASSWORD", "apppassword"),
}


def get_connection():
    return psycopg.connect(**DB_CONFIG, row_factory=dict_row)


def initialize_database():
    for attempt in range(20):
        try:
            with get_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute("""
                        CREATE TABLE IF NOT EXISTS users (
                            id SERIAL PRIMARY KEY,
                            name VARCHAR(100) NOT NULL,
                            email VARCHAR(150) UNIQUE NOT NULL
                        )
                    """)
                    cursor.execute("""
                        INSERT INTO users (name, email)
                        VALUES
                            ('Ivan Petrenko', 'ivan@example.com'),
                            ('Olha Kovalenko', 'olha@example.com')
                        ON CONFLICT (email) DO NOTHING
                    """)
            app.logger.info("Database initialized")
            return
        except psycopg.OperationalError:
            app.logger.warning("Database is not ready (attempt %s/20)", attempt + 1)
            time.sleep(2)
    raise RuntimeError("Could not connect to the database")


@app.get("/health")
def health():
    try:
        with get_connection() as connection:
            connection.execute("SELECT 1")
        return jsonify(status="healthy"), 200
    except psycopg.Error:
        return jsonify(status="unhealthy"), 503


@app.get("/users")
def get_users():
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT id, name, email FROM users ORDER BY id")
                users = cursor.fetchall()
        return jsonify(users), 200
    except psycopg.Error:
        app.logger.exception("Failed to fetch users")
        return jsonify(error="Database error"), 500


if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000)
