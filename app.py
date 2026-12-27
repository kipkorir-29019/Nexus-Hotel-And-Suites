import sqlite3
import smtplib
import threading
from email.message import EmailMessage
from flask import Flask, render_template, request, jsonify, session, redirect, url_for

app = Flask(__name__)
app.secret_key = "nexus_hotel_secret_key_change_me"
ADMIN_PASSWORD = "@Kipkorir032"
DB_NAME = "nexus.db"

# --- Email Alert Settings ---
HOTEL_EMAIL = "nexushotelandsuites@gmail.com"
HOTEL_APP_PASSWORD = "kquy wmyg iulj getk"
ADMIN_ALERT_EMAIL = "devngeno@gmail.com"

def send_booking_alert(guest_name, email, phone, property_name, check_in, check_out, guests):
    def _send():
        try:
            # 1. Email alert to Hotel Admin
            admin_msg = EmailMessage()
            admin_msg["Subject"] = f"New Booking: {property_name} - {guest_name}"
            admin_msg["From"] = HOTEL_EMAIL
            admin_msg["To"] = ADMIN_ALERT_EMAIL
            admin_msg.set_content(
                f"New Room Booking at Nexus Hotel & Suites!\n\n"
                f"Guest Name: {guest_name}\n"
                f"Email: {email}\n"
                f"Phone: {phone}\n"
                f"Property/Suite: {property_name}\n"
                f"Check-in: {check_in}\n"
                f"Check-out: {check_out}\n"
                f"Guests: {guests}\n\n"
                f"View in Admin Dashboard: http://127.0.0.1:5000/admin"
            )

            # 2. Confirmation receipt email to Guest
            guest_msg = EmailMessage()
            guest_msg["Subject"] = f"Booking Confirmation — Nexus Hotel & Suites ({property_name})"
            guest_msg["From"] = f"Nexus Hotel & Suites <{HOTEL_EMAIL}>"
            guest_msg["To"] = email
            guest_msg.set_content(
                f"Dear {guest_name},\n\n"
                f"Thank you for choosing Nexus Hotel & Suites! We have received your reservation request.\n\n"
                f"--- Reservation Summary ---\n"
                f"Suite / Property: {property_name}\n"
                f"Check-in Date: {check_in}\n"
                f"Check-out Date: {check_out}\n"
                f"Number of Guests: {guests}\n"
                f"Contact Phone: {phone}\n\n"
                f"Our reservations team will contact you shortly to finalize your check-in details. "
                f"If you need to modify your stay, simply reply to this email.\n\n"
                f"Warm regards,\n"
                f"Nexus Hotel & Suites Reservations Team"
            )

            # Connect to Gmail's SMTP server
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
                smtp.login(HOTEL_EMAIL, HOTEL_APP_PASSWORD)
                smtp.send_message(admin_msg)
                smtp.send_message(guest_msg)

        except Exception as e:
            print(f"Email alert failed: {e}")

    threading.Thread(target=_send).start()

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            guest_name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            property_name TEXT NOT NULL,
            check_in TEXT NOT NULL,
            check_out TEXT NOT NULL,
            guests INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS recommendations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recommendation TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

# --- HTML Page Routes ---
@app.route("/")
@app.route("/home")
def home():
    return render_template("index.html")

@app.route("/properties")
def properties():
    return render_template("properties.html")

@app.route("/services")
def services():
    return render_template("services.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

# --- API Endpoint for contact.html ---
@app.route("/api/contact", methods=["POST"])
def handle_contact():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data received."}), 400

    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    phone = data.get("phone", "").strip()
    message = data.get("message", "").strip()

    if not name or not email or not message:
        return jsonify({"error": "Name, email, and message are required."}), 400

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO messages (name, email, phone, message) VALUES (?, ?, ?, ?)",
        (name, email, phone, message)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Thank you! Your message has been sent to Nexus Hotel & Suites."}), 201

# --- API Endpoint for services.html ---
@app.route("/api/recommendations", methods=["POST"])
def handle_recommendation():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data received."}), 400

    recommendation = data.get("recomendation", "").strip()
    if not recommendation:
        return jsonify({"error": "Please enter a recommendation first."}), 400

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO recommendations (recommendation) VALUES (?)",
        (recommendation,)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Thank you! Your recommendation has been saved."}), 201

# --- API Endpoint for Room Bookings ---
@app.route("/api/bookings", methods=["POST"])
def handle_booking():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data received."}), 400

    guest_name = data.get("guest_name", "").strip()
    email = data.get("email", "").strip()
    phone = data.get("phone", "").strip()
    property_name = data.get("property_name", "").strip()
    check_in = data.get("check_in", "").strip()
    check_out = data.get("check_out", "").strip()
    guests = str(data.get("guests", "")).strip()

    if not all([guest_name, email, phone, property_name, check_in, check_out, guests]):
        return jsonify({"error": "Please fill in all booking fields."}), 400

    conn = get_db_connection()
    conn.execute(
        """INSERT INTO bookings 
            (guest_name, email, phone, property_name, check_in, check_out, guests) 
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (guest_name, email, phone, property_name, check_in, check_out, guests)
    )
    conn.commit()
    conn.close()

    send_booking_alert(guest_name, email, phone, property_name, check_in, check_out, guests)

    return jsonify({"message": f"Booking confirmed for {property_name}! We will contact you shortly."}), 201

# --- Admin Login & Dashboard Routes ---
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        if request.form.get("password") == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            return redirect(url_for("admin"))
        error = "Incorrect password."
    return render_template("login.html", error=error)

@app.route("/logout")
def logout():
    session.pop("admin_logged_in", None)
    return redirect(url_for("home"))

@app.route("/admin")
def admin():
    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))

    conn = get_db_connection()
    messages = conn.execute("SELECT * FROM messages ORDER BY created_at DESC").fetchall()
    recommendations = conn.execute("SELECT * FROM recommendations ORDER BY created_at DESC").fetchall()
    bookings = conn.execute("SELECT * FROM bookings ORDER BY created_at DESC").fetchall()
    conn.close()
    return render_template(
        "admin.html",
        messages=messages,
        recommendations=recommendations,
        bookings=bookings
    )

@app.route("/admin/delete/<table_name>/<int:item_id>", methods=["POST"])
def delete_item(table_name, item_id):
    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))

    allowed_tables = {"bookings", "messages", "recommendations"}
    if table_name in allowed_tables:
        conn = get_db_connection()
        conn.execute(f"DELETE FROM {table_name} WHERE id = ?", (item_id,))
        conn.commit()
        conn.close()

    return redirect(url_for("admin"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
