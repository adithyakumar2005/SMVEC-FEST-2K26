import sqlite3

# Connect to your database
conn = sqlite3.connect('database/data.db')
cursor = conn.cursor()

# Check the table schema
cursor.execute("PRAGMA table_info(applications);")
columns = cursor.fetchall()

print("📋 applications Table Structure:")
for col in columns:
    print(f"Column ID: {col[0]}, Name: {col[1]}, Type: {col[2]}")

conn.close()
