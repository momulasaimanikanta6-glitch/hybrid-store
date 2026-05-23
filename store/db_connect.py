# db_connect.py
import mysql.connector
from mysql.connector import Error

def get_db_connection():
    """
    Returns a MySQL connection object.
    Edit host/user/password/database to match your local MySQL.
    """
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",    # <-- set your MySQL password
        database="store" # <-- set your DB name
    )
