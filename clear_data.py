import sqlite3

DATABASE = 'database/data.db'

def clear_tables():
    try:
        with sqlite3.connect(DATABASE) as conn:
            c = conn.cursor()
            # Clear visitor logs
            c.execute("DELETE FROM visitor_logs")
            # Clear applications
            c.execute("DELETE FROM applications")
            conn.commit()
            print("✅ Visitor logs and application data cleared successfully.")
    except Exception as e:
        print(f"❌ Error occurred: {e}")

if __name__ == "__main__":
    clear_tables()
