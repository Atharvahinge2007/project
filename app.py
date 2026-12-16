from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error
import os

app = Flask(__name__)
app.secret_key = os.environ["FLASK_SECRET_KEY"]

# Update these settings to match your local MySQL installation.
DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ["DB_PASSWORD"],
    "database": os.environ.get("DB_NAME", "hospital_management_system")
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

def fetch_all(sql, params=None):
    conn = get_db()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params or ())
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

def execute(sql, params=None):
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute(sql, params or ())
        conn.commit()
        return cur.lastrowid
    finally:
        cur.close()
        conn.close()

TABLES = {
    "patients": {
        "title": "Patients", "table": "patients", "pk": "patient_id",
        "columns": ["patient_id", "patient_name", "age", "gender", "DOB", "address", "blood_group"],
        "fields": [
            ("patient_name", "Patient name", "text", True),
            ("age", "Age", "number", False),
            ("gender", "Gender", "select", False, ["male", "female"]),
            ("DOB", "Date of birth", "date", False),
            ("address", "Address", "text", False),
            ("blood_group", "Blood group", "text", False)
        ]
    },
    "departments": {
        "title": "Departments", "table": "departments", "pk": "department_id",
        "columns": ["department_id", "department_name", "location"],
        "fields": [("department_name", "Department name", "text", True), ("location", "Location", "text", False)]
    },
    "doctors": {
        "title": "Doctors", "table": "doctors", "pk": "doctor_id",
        "columns": ["doctor_id", "doctor_name", "specialization", "phone", "department_id"],
        "fields": [("doctor_name", "Doctor name", "text", True), ("specialization", "Specialization", "text", False), ("phone", "Phone", "text", False), ("department_id", "Department ID", "number", False)]
    },
    "nurses": {
        "title": "Nurses", "table": "nurses", "pk": "nurse_id",
        "columns": ["nurse_id", "nurse_name", "phone", "department_id"],
        "fields": [("nurse_name", "Nurse name", "text", True), ("phone", "Phone", "text", False), ("department_id", "Department ID", "number", False)]
    },
    "rooms": {
        "title": "Rooms", "table": "rooms", "pk": "room_id",
        "columns": ["room_id", "room_number", "room_type", "chatrge_per_day", "availability"],
        "fields": [("room_number", "Room number", "text", True), ("room_type", "Room type", "text", False), ("chatrge_per_day", "Charge per day", "number", False), ("availability", "Availability", "text", False)]
    },
    "appointments": {
        "title": "Appointments", "table": "appointments", "pk": "appointment_id",
        "columns": ["appointment_id", "patient_id", "doctor_id", "appointment_date", "appointmant_time", "status"],
        "fields": [("patient_id", "Patient ID", "number", False), ("doctor_id", "Doctor ID", "number", False), ("appointment_date", "Appointment date", "date", False), ("appointmant_time", "Appointment time", "time", False), ("status", "Status", "text", False)]
    },
    "admissions": {
        "title": "Admissions", "table": "admissions", "pk": "admission_id",
        "columns": ["admission_id", "patient_id", "room_id", "admission_date", "discharge_date"],
        "fields": [("patient_id", "Patient ID", "number", False), ("room_id", "Room ID", "number", False), ("admission_date", "Admission date", "date", False), ("discharge_date", "Discharge date", "date", False)]
    },
    "medicines": {
        "title": "Medicines", "table": "medicines", "pk": "medicine_id",
        "columns": ["medicine_id", "medicine_name", "manufacturer", "price", "stock_quantity"],
        "fields": [("medicine_name", "Medicine name", "text", True), ("manufacturer", "Manufacturer", "text", False), ("price", "Price", "number", False), ("stock_quantity", "Stock quantity", "number", False)]
    },
    "prescriptions": {
        "title": "Prescriptions", "table": "prescriptions", "pk": "Prescription_id",
        "columns": ["Prescription_id", "Patient_id", "Doctor_id", "Medicine_id", "Prescription_date", "Dosage", "Duration"],
        "fields": [("Patient_id", "Patient ID", "number", False), ("Doctor_id", "Doctor ID", "number", False), ("Medicine_id", "Medicine ID", "number", False), ("Prescription_date", "Prescription date", "date", False), ("Dosage", "Dosage", "text", False), ("Duration", "Duration", "text", False)]
    },
    "bills": {
        "title": "Bills", "table": "bills", "pk": "Bill_id",
        "columns": ["Bill_id", "Patient_id", "Bill_date", "Total_amount", "Bill_status"],
        "fields": [("Patient_id", "Patient ID", "number", False), ("Bill_date", "Bill date", "date", False), ("Total_amount", "Total amount", "number", False), ("Bill_status", "Bill status", "text", False)]
    },
    "payments": {
        "title": "Payments", "table": "payments", "pk": "Payment_id",
        "columns": ["Payment_id", "Bill_id", "Payment_date", "Amount_paid", "Payment_method"],
        "fields": [("Bill_id", "Bill ID", "number", False), ("Payment_date", "Payment date", "date", False), ("Amount_paid", "Amount paid", "number", False), ("Payment_method", "Payment method", "text", False)]
    },
    "medical_records": {
        "title": "Medical Records", "table": "medical_records", "pk": "Record_id",
        "columns": ["Record_id", "Patient_id", "Doctor_id", "Diagnosis", "Treatment", "Record_date"],
        "fields": [("Patient_id", "Patient ID", "number", False), ("Doctor_id", "Doctor ID", "number", False), ("Diagnosis", "Diagnosis", "text", False), ("Treatment", "Treatment", "text", False), ("Record_date", "Record date", "date", False)]
    }
}

@app.route("/")
def dashboard():
    counts = {}
    conn = get_db()
    try:
        cur = conn.cursor()
        for key, config in TABLES.items():
            cur.execute(f"SELECT COUNT(*) FROM `{config['table']}`")
            counts[key] = cur.fetchone()[0]
        cur.execute("SELECT COALESCE(SUM(Total_amount),0) FROM bills")
        total_billed = cur.fetchone()[0]
        cur.execute("SELECT COALESCE(SUM(Amount_paid),0) FROM payments")
        total_paid = cur.fetchone()[0]
        cur.execute("SELECT patient_name, age, gender, blood_group FROM patients ORDER BY patient_id DESC LIMIT 5")
        recent_patients = cur.fetchall()
        return render_template("dashboard.html", counts=counts, total_billed=total_billed,
                               total_paid=total_paid, recent_patients=recent_patients, tables=TABLES)
    finally:
        cur.close()
        conn.close()

@app.route("/<key>")
def list_records(key):
    config = TABLES.get(key)
    if not config:
        flash("That section was not found.", "error")
        return redirect(url_for("dashboard"))
    rows = fetch_all(f"SELECT * FROM `{config['table']}` ORDER BY `{config['pk']}` DESC")
    return render_template("records.html", key=key, config=config, rows=rows, tables=TABLES)

@app.route("/<key>/add", methods=["GET", "POST"])
def add_record(key):
    config = TABLES.get(key)
    if not config:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        fields = config["fields"]
        names, values = [], []
        for field in fields:
            name = field[0]
            value = request.form.get(name) or None
            names.append(f"`{name}`")
            values.append(value)
        placeholders = ", ".join(["%s"] * len(names))
        sql = f"INSERT INTO `{config['table']}` ({', '.join(names)}) VALUES ({placeholders})"
        try:
            execute(sql, values)
            flash(f"{config['title']} record added successfully.", "success")
            return redirect(url_for("list_records", key=key))
        except Error as err:
            flash(f"Could not save record: {err}", "error")
    return render_template("form.html", key=key, config=config, tables=TABLES)

@app.errorhandler(Error)
def database_error(error):
    return render_template("error.html", error=str(error), tables=TABLES), 500

if __name__ == "__main__":
    app.run(debug=True)
