# routes/admin_routes.py
from flask import Blueprint, render_template, request, redirect, url_for

admin_bp = Blueprint("admin", __name__)

MOCK_APPOINTMENTS = [
    {"id": 1, "patient_name": "Ahmed Mahmoud", "doctor_name": "Dr. Sarah - Internal Medicine", "date_time": "2026-12-10 11:00", "status": "accepted"},
    {"id": 2, "patient_name": "Mona Hassan", "doctor_name": "Dr. Karim - Orthopedics", "date_time": "2026-12-11 13:30", "status": "rejected"},
]

@admin_bp.route("/admin")
def dashboard():
    return render_template("admin_dashboard.html", appointments=MOCK_APPOINTMENTS)

@admin_bp.route("/admin/update-status", methods=["POST"])
def update_status():
    appt_id = int(request.form.get("appointment_id"))
    new_status = request.form.get("status")
    for appt in MOCK_APPOINTMENTS:
        if appt["id"] == appt_id:
            appt["status"] = new_status
            break
    return redirect(url_for("admin.dashboard"))