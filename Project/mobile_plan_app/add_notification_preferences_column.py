import sqlite3
import json

# Connect to database
conn = sqlite3.connect(r'c:\Users\priyadharshini.rs\Documents\Project\mobile_plan_app\mobile_plan_app.db')
cursor = conn.cursor()

try:
    # Check if column exists
    cursor.execute('PRAGMA table_info(users)')
    columns = [col[1] for col in cursor.fetchall()]
    
    if 'notification_preferences' not in columns:
        print("Adding notification_preferences column...")
        
        # Add the column with default preferences
        cursor.execute('''
            ALTER TABLE users 
            ADD COLUMN notification_preferences TEXT DEFAULT '{"usage_alerts":true,"expiry_alerts":true,"email":true,"sms":true,"push":true,"promotional":false}'
        ''')
        
        # Set default preferences for existing users
        default_prefs = {
            "usage_alerts": True,
            "expiry_alerts": True,
            "email": True,
            "sms": True,
            "push": True,
            "promotional": False
        }
        default_prefs_json = json.dumps(default_prefs)
        
        cursor.execute('''
            UPDATE users 
            SET notification_preferences = ?
            WHERE notification_preferences IS NULL
        ''', (default_prefs_json,))
        
        conn.commit()
        print(f"✅ Successfully added notification_preferences column")
        print(f"✅ Updated {cursor.rowcount} existing users with default preferences")
    else:
        print("⚠️ notification_preferences column already exists")
    
    # Verify the column was added
    cursor.execute('PRAGMA table_info(users)')
    columns = cursor.fetchall()
    print("\nCurrent columns in users table:")
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")

except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e):
        print("⚠️ Column already exists (duplicate column error)")
    else:
        print(f"❌ Error: {e}")
        raise
finally:
    conn.close()
    print("\n✅ Database connection closed")
