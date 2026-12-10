import sqlite3
import os

db_path = "mass_comm.db"
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in cursor.fetchall()]

    if "reset_token" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN reset_token VARCHAR(512)")
        print("Added reset_token column to users table.")

    if "reset_token_expires_at" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN reset_token_expires_at DATETIME")
        print("Added reset_token_expires_at column to users table.")

    conn.commit()
    conn.close()
    print("Database schema update completed successfully.")
else:
    print("mass_comm.db does not exist yet. Will be auto-created on startup.")
