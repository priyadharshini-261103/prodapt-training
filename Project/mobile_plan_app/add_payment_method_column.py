import sqlite3

# Connect to database
conn = sqlite3.connect('mobile_plan_app.db')
cursor = conn.cursor()

# Add payment_method column
try:
    cursor.execute("ALTER TABLE orders ADD COLUMN payment_method TEXT DEFAULT 'mock_payment'")
    conn.commit()
    print("✅ Successfully added payment_method column to orders table")
except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e):
        print("ℹ️ payment_method column already exists")
    else:
        print(f"❌ Error: {e}")

# Verify the column was added
cursor.execute("PRAGMA table_info(orders)")
columns = cursor.fetchall()
print("\n📋 Current orders table schema:")
for col in columns:
    print(f"  - {col[1]} ({col[2]})")

conn.close()
