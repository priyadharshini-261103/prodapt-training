"""
Database initialization script for the telecom network simulator.
Run this script once before running the simulator or demos.
"""

import os
import mysql.connector
from mysql.connector import Error

DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "root"
DB_NAME = "telecom"
SCHEMA_FILE = "schema.sql"


def init_database():
    """Initialize the database with schema and verify tables."""
    print("🔄 Initializing database...")

    if not os.path.exists(SCHEMA_FILE):
        print(f"❌ Schema file '{SCHEMA_FILE}' not found.")
        return False

    try:
        print("  ⏳ Connecting to MySQL...")
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD
        )
        cursor = conn.cursor()

        # Drop existing database and create new
        print(f"  ⏳ Dropping and creating database '{DB_NAME}'...")
        cursor.execute(f"DROP DATABASE IF EXISTS {DB_NAME}")
        cursor.execute(f"CREATE DATABASE {DB_NAME}")
        cursor.execute(f"USE {DB_NAME}")

        # Read schema file
        print("  ⏳ Executing schema statements...")
        with open(SCHEMA_FILE, 'r') as f:
            schema_lines = f.readlines()

        statement_lines = []
        for line in schema_lines:
            line = line.strip()
            if not line or line.startswith("--"):
                continue
            statement_lines.append(line)
            if line.endswith(";"):
                statement = " ".join(statement_lines)
                try:
                    cursor.execute(statement)
                    conn.commit()
                except Error as e:
                    print(f"❌ Failed to execute statement:\n{statement}\nError: {e}")
                    conn.rollback()
                    raise
                statement_lines = []

        # Verify tables
        print("  ⏳ Verifying tables...")
        cursor.execute("SHOW TABLES")
        existing_tables = {t[0] for t in cursor.fetchall()}
        required_tables = {
            'nodes', 'links', 'packets', 'flows', 'link_load_log',
            'metrics', 'failures', 'events_log'
        }

        missing = required_tables - existing_tables
        if missing:
            print(f"❌ Missing tables: {', '.join(sorted(missing))}")
            raise Exception("Schema verification failed.")
        print(f"✅ All required tables created: {', '.join(sorted(existing_tables))}")

        # Grant privileges
        cursor.execute(f"GRANT ALL PRIVILEGES ON {DB_NAME}.* TO '{DB_USER}'@'localhost'")
        cursor.execute("FLUSH PRIVILEGES")
        print("✅ Database privileges granted")

        return True

    except Error as e:
        print(f"❌ MySQL Error: {e}")
        return False

    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()
            print("Database connection closed.")


def cleanup_database():
    """Drop the database for cleanup."""
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD
        )
        cursor = conn.cursor()
        cursor.execute(f"DROP DATABASE IF EXISTS {DB_NAME}")
        print(f"✅ Database '{DB_NAME}' dropped successfully.")
    except Error as e:
        print(f"❌ Cleanup error: {e}")
        raise
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()


if __name__ == "__main__":
    if init_database():
        print("\n✨ Database initialized successfully! You can now run the simulator.")
    else:
        print("\n❌ Database initialization failed. Please check the errors above.")
