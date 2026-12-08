from flask import Blueprint, render_template, request, redirect, url_for, session
from db import get_connection

patient_bp = Blueprint("patient", __name__)


@patient_bp.route("/patient/home", methods=["GET"])
def patient_home():
    search_query = request.args.get("q", "").strip()
    doctors = []
    appointments = []

    conn = get_connection()
    cursor = conn.cursor()

    if search_query:
        raw_sql = (
            f"SELECT id, name, email, role FROM users "
            f"WHERE role = 'doctor' AND name LIKE '%{search_query}%'"
        )
        cursor.execute(raw_sql)
        doctors = cursor.fetchall()
    else:
        cursor.execute("SELECT id, name, email, role FROM users WHERE role = 'doctor'")
        doctors = cursor.fetchall()

    patient_id = session.get("user_id")
    if patient_id:
        cursor.execute(
            "SELECT * FROM appointments WHERE patient_id = ?",
            (patient_id,),
        )
        appointments = cursor.fetchall()

    conn.close()
    return render_template(
        "patient_home.html",
        doctors=doctors,
        appointments=appointments,
        search_query=search_query,
    )


@patient_bp.route("/patient/book", methods=["POST"])
def book_appointment():
    doctor_name = request.form.get("doctor_name", "").strip()
    date_time = request.form.get("date_time", "").strip()
    patient_id = session.get("user_id")

    if patient_id and doctor_name and date_time:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO appointments (patient_id, doctor_name, date_time, status) "
            "VALUES (?, ?, ?, 'pending')",
            (patient_id, doctor_name, date_time),
        )
        conn.commit()
        conn.close()

    return redirect(url_for("patient.patient_home"))


@patient_bp.route("/appointment", methods=["GET"])
def view_appointment():
    appointment_id = request.args.get("id")
    appointment = None

    if appointment_id:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM appointments WHERE id = ?",
            (appointment_id,),
        )
        appointment = cursor.fetchone()
        conn.close()

    return render_template("appointment_details.html", appointment=appointment)