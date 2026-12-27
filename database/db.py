"""All data access lives here, so DynamoDB can replace SQLite later."""
import sqlite3, uuid
from datetime import datetime, timezone
from flask import g, current_app

def conn():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db

def init(app):
    with sqlite3.connect(app.config["DATABASE"]) as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY, name TEXT, email TEXT UNIQUE,
            password TEXT, processed INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS transcripts(id TEXT PRIMARY KEY, user_id TEXT, title TEXT,
            filename TEXT, text TEXT, duration REAL, created TEXT);""")
    @app.teardown_appcontext
    def close(e):
        if "db" in g:
            g.pop("db").close()

def create_user(name, email, password_hash):
    with conn() as c:
        uid = uuid.uuid4().hex
        c.execute("INSERT INTO users(id,name,email,password) VALUES(?,?,?,?)",
                  (uid, name, email, password_hash))
    return uid

def get_user(field, value):
    assert field in ("id", "email")
    return conn().execute(f"SELECT * FROM users WHERE {field}=?", (value,)).fetchone()

def add(user_id, title, filename, text, duration):
    tid = uuid.uuid4().hex
    with conn() as c:
        c.execute("INSERT INTO transcripts VALUES(?,?,?,?,?,?,?)",
            (tid, user_id, title, filename, text, duration, datetime.now(timezone.utc).isoformat()))
        c.execute("UPDATE users SET processed=processed+1 WHERE id=?", (user_id,))
    return tid

def search(user_id, q="", limit=-1):
    like = "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
    return conn().execute("""SELECT * FROM transcripts WHERE user_id=? AND
        (title LIKE ? ESCAPE '\\' OR filename LIKE ? ESCAPE '\\' OR text LIKE ? ESCAPE '\\')
        ORDER BY created DESC LIMIT ?""", (user_id, like, like, like, limit)).fetchall()

def get(user_id, tid):
    return conn().execute("SELECT * FROM transcripts WHERE id=? AND user_id=?", (tid, user_id)).fetchone()

def delete(user_id, tid):
    with conn() as c:
        c.execute("DELETE FROM transcripts WHERE id=? AND user_id=?", (tid, user_id))
