"""
Person 2 - Database connection helper.
Shared by main_loop.py and api_server.py.
"""
import mysql.connector
from mysql.connector import pooling

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "your_password_here",   # <-- update this
    "database": "urban_flood",
}

_pool = None


def get_pool():
    global _pool
    if _pool is None:
        _pool = pooling.MySQLConnectionPool(
            pool_name="flood_pool", pool_size=5, **DB_CONFIG
        )
    return _pool


def get_connection():
    return get_pool().get_connection()
