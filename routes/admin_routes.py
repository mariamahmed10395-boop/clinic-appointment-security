from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, session, abort
from db import get_connection

admin_bp = Blueprint("admin", __name__)

ALLOWED_STATUSES = {"pending", "accepted", "rejected", "completed"}


def staff_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("auth.login"))
        if session.get("role") not in ("admin", "doctor"):
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route("/admin")
@staff_required
def dashboard():
    conn = get_connection()
    appointments = conn.execute(
        """
        SELECT a.id,
               u.name AS patient_name,
               a.doctor_name,
               a.date_time,
               a.status
        FROM appointments a
        JOIN users u ON a.patient_id = u.id
        ORDER BY a.id DESC
        """
    ).fetchall()
    conn.close()
    return render_template("admin_dashboard.html", appointments=appointments)


@admin_bp.route("/admin/update-status", methods=["POST"])
@staff_required
def update_status():
    appt_id_raw = request.form.get("appointment_id", "")
    new_status = request.form.get("status", "").strip()

    if appt_id_raw.isdigit() and new_status in ALLOWED_STATUSES:
        appt_id = int(appt_id_raw)
        conn = get_connection()
        conn.execute(
            "UPDATE appointments SET status = ? WHERE id = ?",
            (new_status, appt_id),
        )
        conn.commit()
        conn.close()

    return redirect(url_for("admin.dashboard"))