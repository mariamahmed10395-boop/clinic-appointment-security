import sqlite3
from flask import Blueprint, render_template, render_template_string, request, redirect, url_for, session, flash
from db import get_connection

auth_bp = Blueprint("auth", __name__)


# النسخة غير المؤمنة (مقصودة للمشروع)
@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        role = request.form.get("role", "patient")

        conn = get_connection()
        try:
            conn.execute(
                f"INSERT INTO users (name, email, password, role) "
                f"VALUES ('{name}', '{email}', '{password}', '{role}')"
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
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        conn = get_connection()
        user = conn.execute(
            f"SELECT * FROM users WHERE email = '{email}' AND password = '{password}'"
        ).fetchone()
        conn.close()

        if user:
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


# صفحة رئيسية مؤقتة
@auth_bp.route("/")
def home():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    return render_template_string(
        "<h2>Welcome {{ session['name'] }} ({{ session['role'] }})</h2>"
        "<a href='/logout'>Logout</a>"
    )