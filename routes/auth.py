from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, session
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database.db import get_db_connection

import re
import sqlite3

auth_bp = Blueprint("auth", __name__)


# CITIZEN REGISTRATION
@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not all([name, email, phone, password, confirm_password]):
            flash("Please fill in all fields.", "error")
            return redirect(url_for("auth.register"))

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Enter a valid email.", "error")
            return redirect(url_for("auth.register"))

        if not re.fullmatch(r"[0-9]{10}", phone):
            flash("Enter a valid 10-digit phone number.", "error")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("auth.register"))

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(url_for("auth.register"))

        password_hash = generate_password_hash(password)

        conn = get_db_connection()

        try:
            conn.execute("""
                INSERT INTO users
                (name, email, phone, password_hash)
                VALUES (?, ?, ?, ?)
            """, (name, email, phone, password_hash))

            conn.commit()

            flash("Registration successful! Please log in.", "success")
            return redirect(url_for("auth.login"))

        except sqlite3.IntegrityError:
            flash("Email already registered.", "error")

        finally:
            conn.close()

    return render_template("register.html")


# CITIZEN LOGIN
@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_db_connection()

        user = conn.execute("""
            SELECT * FROM users WHERE email = ?
        """, (email,)).fetchone()

        conn.close()

        if user and check_password_hash(user["password_hash"], password):

            session.clear()

            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]

            if user["role"] == "citizen":
                return redirect(url_for("citizen.dashboard"))

            elif user["role"] == "admin":
                return redirect(url_for("admin.dashboard"))

            elif user["role"] == "worker":
                return redirect(url_for("worker.dashboard"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


# LOGOUT
@auth_bp.route("/logout")
def logout():

    session.clear()

    flash("You have successfully logged out.", "success")

    return redirect(url_for("auth.login"))