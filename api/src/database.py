from contextlib import contextmanager
import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
from config import DATABASE_URL, DB_POOL_MIN_CONN, DB_POOL_MAX_CONN

# Initialize connection pool
connection_pool = None

def initialize_pool():
    """Initialize the database connection pool"""
    global connection_pool
    connection_pool = psycopg2.pool.SimpleConnectionPool(
        DB_POOL_MIN_CONN,
        DB_POOL_MAX_CONN,
        DATABASE_URL
    )

def close_pool():
    """Close all connections in the pool"""
    if connection_pool:
        connection_pool.closeall()

@contextmanager
def get_db_connection():
    """Context manager for database connections"""
    conn = connection_pool.getconn()
    try:
        yield conn
    finally:
        connection_pool.putconn(conn)

@contextmanager
def get_db_cursor(conn):
    """Context manager for database cursors"""
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    try:
        yield cursor
    finally:
        cursor.close()
