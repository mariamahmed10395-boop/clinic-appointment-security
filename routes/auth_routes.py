import re
import sqlite3
from flask import Blueprint, render_template, render_template_string, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from db import get_connection

auth_bp = Blueprint("auth", __name__)


def check_password_strength(password):
    errors = []
    if len(password) < 8:
        errors.append("Password must be at least 8 characters.")
    if not re.search(r"[A-Z]", password):
        errors.append("Password must contain an uppercase letter.")
    if not re.search(r"[a-z]", password):
        errors.append("Password must contain a lowercase letter.")
    if not re.search(r"[0-9]", password):
        errors.append("Password must contain a number.")
    if not re.search(r"[^A-Za-z0-9]", password):
        errors.append("Password must contain a special character.")
    return errors


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        role = "patient"  # الـ role بيتحدد من السيرفر وبنتجاهل اللي جاي من الفورم

        errors = check_password_strength(password)
        if errors:
            for e in errors:
                flash(e)
            return redirect(url_for("auth.register"))

        password_hash = generate_password_hash(password)

        conn = get_connection()
        try:
            conn.execute(
                "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
                (name, email, password_hash, role),
            )
            conn.commit()
        except sqlite3.IntegrityError:
            flash("This email is already registered.")
            return redirect(url_for("auth.register"))
        finally:
            conn.close()

        flash("Account created. Please login.")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        conn = get_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            if user["role"] in ("admin", "doctor"):
                return redirect(url_for("admin.dashboard"))
            return redirect(url_for("auth.home"))

        flash("Wrong email or password.")

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))


@auth_bp.route("/")
def home():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    return render_template_string(
        "<h2>Welcome {{ session['name'] }} ({{ session['role'] }})</h2>"
        "<a href='/logout'>Logout</a>"
    )