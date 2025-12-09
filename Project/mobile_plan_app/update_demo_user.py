import sqlite3

# Connect to database
conn = sqlite3.connect('mobile_plan_app.db')
cursor = conn.cursor()

# Update demo user: data 9.5GB, voice 100 minutes remaining, SMS 10 remaining
cursor.execute('UPDATE users SET data_used_gb = 9.5, voice_minutes = 100, sms_count = 10 WHERE email = ?', ('demo@example.com',))
conn.commit()

# Verify the update
cursor.execute('SELECT email, data_used_gb, data_total_gb, voice_minutes, sms_count FROM users WHERE email = ?', ('demo@example.com',))
result = cursor.fetchone()

if result:
    print(f"✅ Updated demo user:")
    print(f"   Email: {result[0]}")
    print(f"   Data Used: {result[1]}GB / {result[2]}GB ({result[1]/result[2]*100:.1f}%)")
    print(f"   Voice Minutes Remaining: {result[3]} (400 used out of 500 = 80% used)")
    print(f"   SMS Remaining: {result[4]} (90 sent out of 100 = 90% used)")
else:
    print("❌ Demo user not found")

conn.close()
