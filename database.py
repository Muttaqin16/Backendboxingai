import mysql.connector
from mysql.connector import Error


def get_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="db_boxingai"
        )
        return connection
    except Error as e:
        raise Exception(f"Database connection failed: {str(e)}")