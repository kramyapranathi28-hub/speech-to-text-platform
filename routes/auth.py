from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from database import db

bp = Blueprint("auth", __name__)

def login_required(view):
    @wraps(view)
    def wrapped(*a, **kw):
        if not session.get("uid") or not db.get_user("id", session["uid"]):
            return redirect(url_for("auth.login"))
        return view(*a, **kw)
    return wrapped

def sign_in(uid, name):
    session.clear()
    session.update(uid=uid, name=name)
    return redirect(url_for("main.dashboard"))

@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        pw = request.form.get("password", "")
        if not name or "@" not in email or len(pw) < 8:
            flash("Enter your name, a valid email and a password of 8+ characters.")
        elif db.get_user("email", email):
            flash("That email is already registered. Please log in.")
        else:
            return sign_in(db.create_user(name, email, generate_password_hash(pw)), name)
    return render_template("auth.html", register=True)

@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = db.get_user("email", request.form.get("email", "").strip().lower())
        if user and check_password_hash(user["password"], request.form.get("password", "")):
            return sign_in(user["id"], user["name"])
        flash("Incorrect email or password.")
    return render_template("auth.html", register=False)

@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
