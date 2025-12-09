"""
Database initialization script
"""
import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

def init_database():
    load_dotenv()
    
    # Get database credentials from environment variables
    config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', '')
    }

    print("\nAttempting to connect to MySQL with following settings:")
    print(f"Host: {config['host']}")
    print(f"User: {config['user']}")
    print(f"Password: {'[set]' if config['password'] else '[not set]'}")

    try:
        print("\nTrying to connect to MySQL server...")
        # First connect without database to create it
        connection = mysql.connector.connect(**config)
        cursor = connection.cursor()
        
        # Read and execute the schema.sql file
        with open('database/schema.sql', 'r') as file:
            # Split the file into individual statements
            statements = file.read().split(';')
            for statement in statements:
                if statement.strip():
                    cursor.execute(statement + ';')
        
        connection.commit()
        print("Database initialized successfully!")
        
    except Error as e:
        print(f"Error initializing database: {e}")
    finally:
        if 'connection' in locals() and connection.is_connected():
            cursor.close()
            connection.close()

if __name__ == "__main__":
    init_database()
