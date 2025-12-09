import sqlite3

# Connect to database
conn = sqlite3.connect('mobile_plan_app.db')
cursor = conn.cursor()

# Check current values
cursor.execute('SELECT email, data_used_gb, data_total_gb, voice_minutes, sms_count FROM users WHERE email = ?', ('demo@example.com',))
result = cursor.fetchone()

if result:
    print(f"📊 Current demo user values:")
    print(f"   Email: {result[0]}")
    print(f"   Data: {result[1]}GB / {result[2]}GB")
    print(f"   Voice: {result[3]} minutes remaining")
    print(f"   SMS: {result[4]} remaining")
else:
    print("❌ Demo user not found")

conn.close()
