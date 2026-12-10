
import os
import time

import mysql.connector
from mysql.connector import Error


def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "student_user"),
        password=os.getenv("DB_PASSWORD", "student_pass"),
        database=os.getenv("DB_NAME", "student_db"),
        port=int(os.getenv("DB_PORT", "3306")),
    )


def initialize_database():
    connection = None
    cursor = None

    for attempt in range(10):
        try:
            connection = get_db_connection()
            cursor = connection.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(120) NOT NULL UNIQUE,
                    department VARCHAR(100) NOT NULL
                )
            """)

            connection.commit()
            print("Database initialized successfully!")
            return

        except Error as error:
            print(
                f"Database connection attempt "
                f"{attempt + 1} failed: {error}"
            )
            time.sleep(5)

        finally:
            if cursor:
                cursor.close()
                cursor = None

            if connection and connection.is_connected():
                connection.close()
                connection = None

    raise RuntimeError(
        "Could not initialize the database after 10 attempts."
    )
