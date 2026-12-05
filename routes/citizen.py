from flask import request, flash
import os
import uuid
from werkzeug.utils import secure_filename
from database.db import get_db_connection
from flask import Blueprint, render_template, session, redirect, url_for

citizen_bp = Blueprint("citizen", __name__)


@citizen_bp.route("/citizen/dashboard")
def dashboard():

    if "user_id" not in session or session.get("role") != "citizen":
        return redirect(url_for("auth.login"))

    return render_template(
        "citizen/dashboard.html",
        name=session["name"]
    )
@citizen_bp.route("/report", methods=["GET", "POST"])
def report():

    if "user_id" not in session or session.get("role") != "citizen":
        return redirect(url_for("auth.login"))

    if request.method == "POST":

        category = request.form.get("category")
        description = request.form.get("description", "").strip()
        address = request.form.get("address", "").strip()

        latitude = request.form.get("latitude")
        longitude = request.form.get("longitude")

        photo = request.files.get("photo")

        if not all([category, description, latitude, longitude, photo]):
            flash("Please complete all required fields.", "error")
            return redirect(url_for("citizen.report"))

        try:
            latitude = float(latitude)
            longitude = float(longitude)

            if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
                raise ValueError

        except (ValueError, TypeError):
            flash("Invalid GPS coordinates.", "error")
            return redirect(url_for("citizen.report"))

        allowed_extensions = {"jpg", "jpeg", "png", "webp"}

        if not photo.filename or "." not in photo.filename:
            flash("Please upload a valid photograph.", "error")
            return redirect(url_for("citizen.report"))

        extension = photo.filename.rsplit(".", 1)[1].lower()

        if extension not in allowed_extensions:
            flash("Only JPG, JPEG, PNG and WEBP images are allowed.", "error")
            return redirect(url_for("citizen.report"))

        filename = secure_filename(photo.filename)

        unique_filename = f"{uuid.uuid4().hex}_{filename}"

        upload_folder = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "static", "uploads"
        )

        os.makedirs(upload_folder, exist_ok=True)

        photo.save(os.path.join(upload_folder, unique_filename))

        complaint_id = "CLN" + uuid.uuid4().hex[:8].upper()

        conn = get_db_connection()

        conn.execute("""
            INSERT INTO complaints (
                complaint_id, user_id, category,
                description, photo, latitude,
                longitude, address
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            complaint_id,
            session["user_id"],
            category,
            description,
            unique_filename,
            latitude,
            longitude,
            address
        ))

        conn.commit()
        conn.close()

        flash(f"Complaint submitted successfully! ID: {complaint_id}", "success")

        return redirect(url_for("citizen.dashboard"))

    return render_template("citizen/report.html")