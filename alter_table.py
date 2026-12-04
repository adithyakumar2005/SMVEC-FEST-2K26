import sqlite3

DATABASE = 'database/data.db'

def alter_applications_table():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Check if column already exists
    cursor.execute("PRAGMA table_info(applications)")
    columns = [col[1] for col in cursor.fetchall()]
    
    if 'phone' not in columns:
        cursor.execute("ALTER TABLE applications ADD COLUMN phone TEXT")
        print("[✅] 'phone' column added to applications table.")
    else:
        print("[ℹ️] 'phone' column already exists.")
    
    conn.commit()
    conn.close()

if __name__ == '__main__':
    alter_applications_table()
