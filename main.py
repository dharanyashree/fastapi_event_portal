from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import sqlite3

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")


# ---------- DB ----------
def get_db():
    return sqlite3.connect("events.db")


def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("CREATE TABLE IF NOT EXISTS users (username TEXT, password TEXT, role TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, description TEXT, date TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS registrations (username TEXT, event_id INTEGER)")

    # create admin if not exists
    cur.execute("SELECT * FROM users WHERE username='admin'")
    if not cur.fetchone():
        cur.execute("INSERT INTO users VALUES ('admin','admin','admin')")

    conn.commit()
    conn.close()


init_db()


# ---------- ROUTES ----------
@app.get("/")
def home():
    return FileResponse("static/login.html")


@app.get("/admin")
def admin():
    return FileResponse("static/admin.html")


@app.get("/student")
def student():
    return FileResponse("static/student.html")


@app.get("/my-events-page")
def my_events_page():
    return FileResponse("static/my_events.html")


@app.get("/register")
def register_page():
    return FileResponse("static/register.html")


# ---------- AUTH ----------
@app.post("/register")
def register(username: str = Form(...), password: str = Form(...)):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("INSERT INTO users VALUES (?, ?, ?)", (username, password, "student"))

    conn.commit()
    conn.close()

    return RedirectResponse("/", status_code=303)


@app.post("/login")
def login(username: str = Form(...), password: str = Form(...)):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT role FROM users WHERE username=? AND password=?", (username, password))
    user = cur.fetchone()

    conn.close()

    if not user:
        return JSONResponse({"error": "Invalid login"}, status_code=401)

    role = user[0]

    res = RedirectResponse("/admin" if role == "admin" else "/student", status_code=303)
    res.set_cookie("user", username)
    res.set_cookie("role", role)

    return res


# ---------- EVENTS ----------
@app.get("/events")
def get_events():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT id, title, description, date FROM events")
    rows = cur.fetchall()

    conn.close()

    return [{"id": r[0], "title": r[1], "description": r[2], "date": r[3]} for r in rows]


@app.post("/events")
def add_event(title: str = Form(...), description: str = Form(...), date: str = Form(...), request: Request = None):
    if request.cookies.get("role") != "admin":
        return {"message": "Only admin allowed"}

    conn = get_db()
    cur = conn.cursor()

    cur.execute("INSERT INTO events (title, description, date) VALUES (?, ?, ?)", (title, description, date))

    conn.commit()
    conn.close()

    return RedirectResponse("/admin", status_code=303)



# ---------- MY EVENTS ----------
@app.get("/my-events")
def my_events(request: Request):
    user = request.cookies.get("user")

    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT events.title, events.description, events.date
        FROM registrations
        JOIN events ON registrations.event_id = events.id
        WHERE registrations.username=?
    """, (user,))

    rows = cur.fetchall()
    conn.close()

    return [{"title": r[0], "description": r[1], "date": r[2]} for r in rows]

@app.get("/register-event/{event_id}")
def register_event_page(event_id: int):
    return FileResponse("static/event_register.html")

@app.post("/submit-registration")
def submit_registration(
    event_id: int = Form(...),
    name: str = Form(...),
    email: str = Form(...)
):
    conn = get_db()
    cur = conn.cursor()

    # check duplicate
    cur.execute(
        "SELECT * FROM registrations WHERE username=? AND event_id=?",
        (name, event_id)
    )
    if cur.fetchone():
        conn.close()
        return RedirectResponse("/student", status_code=303)

    cur.execute(
        "INSERT INTO registrations VALUES (?, ?)",
        (name, event_id)
    )

    conn.commit()
    conn.close()

    return RedirectResponse("/student", status_code=303)

@app.post("/delete-event")
def delete_event(event_id: int = Form(...), request: Request = None):
    if request.cookies.get("role") != "admin":
        return RedirectResponse("/student", status_code=303)

    conn = get_db()
    cur = conn.cursor()

    # delete registrations first (important)
    cur.execute("DELETE FROM registrations WHERE event_id=?", (event_id,))
    cur.execute("DELETE FROM events WHERE id=?", (event_id,))

    conn.commit()
    conn.close()

    return RedirectResponse("/admin", status_code=303)

@app.get("/check-registration/{event_id}")
def check_registration(event_id: int, request: Request):
    user = request.cookies.get("user")

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM registrations WHERE username=? AND event_id=?",
        (user, event_id)
    )

    result = cur.fetchone()
    conn.close()

    return {"registered": True if result else False}

@app.get("/event/{event_id}")
def get_event(event_id: int):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT title FROM events WHERE id=?", (event_id,))
    event = cur.fetchone()

    conn.close()

    return {"title": event[0] if event else ""}

@app.get("/admin-stats")
def admin_stats():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT events.title, COUNT(registrations.event_id)
        FROM events
        LEFT JOIN registrations ON events.id = registrations.event_id
        GROUP BY events.id
    """)

    rows = cur.fetchall()
    conn.close()

    return [{"title": r[0], "count": r[1]} for r in rows]
