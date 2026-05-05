import sqlite3

def get_db():
    return sqlite3.connect("events.db")


def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("CREATE TABLE IF NOT EXISTS users (username TEXT, password TEXT, role TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, description TEXT, date TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS registrations (username TEXT, event_id INTEGER)")

    conn.commit()
    conn.close()