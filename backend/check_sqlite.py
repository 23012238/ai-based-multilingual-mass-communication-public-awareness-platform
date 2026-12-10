import sqlite3

def check():
    conn = sqlite3.connect('mass_comm.db')
    cursor = conn.cursor()
    cursor.execute("SELECT email, full_name, created_at FROM users")
    rows = cursor.fetchall()
    print("Users in SQLite:")
    for r in rows:
        print(r)
    conn.close()

check()
