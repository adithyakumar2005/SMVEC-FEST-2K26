from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os
from datetime import datetime
from utils.pdf_utils import generate_ticket
from utils.email_utils import send_confirmation_email
from utils.ticket_generator import generate_ticket
from werkzeug.utils import secure_filename
from config import Config
import sys

# Ensure utils path is available
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY

DATABASE = 'database/data.db'
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Create upload folder if not exists
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# ✅ Allowed file type check
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ✅ Initialize DB
def init_db():
    with sqlite3.connect(DATABASE) as conn:
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT,
                college TEXT,
                event_name TEXT NOT NULL,
                event_date TEXT,
                venue TEXT,
                timestamp TEXT NOT NULL,
                upi_id TEXT,
                payment_screenshot TEXT,
                email_sent INTEGER DEFAULT 0
            )
        ''')
        c.execute('''
            CREATE TABLE IF NOT EXISTS visitor_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip_address TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        ''')
        conn.commit()

init_db()

# ✅ Get IP
def get_visitor_ip():
    if request.headers.get('X-Forwarded-For'):
        ip = request.headers.get('X-Forwarded-For').split(',')[0]
    else:
        ip = request.remote_addr
    return ip

# ✅ Log IP
def log_visitor_ip(ip):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with sqlite3.connect(DATABASE) as conn:
        c = conn.cursor()
        c.execute("INSERT INTO visitor_logs (ip_address, timestamp) VALUES (?, ?)", (ip, timestamp))
        conn.commit()

# ✅ Index route
@app.route('/')
def index():
    ip = get_visitor_ip()
    log_visitor_ip(ip)
    return render_template('index.html')

# ✅ Apply route
@app.route("/apply", methods=["GET", "POST"])
def apply():
    if request.method == "POST":
        print("Form submitted.")

        name = request.form.get('name')
        email = request.form.get('email').lower()
        phone = request.form.get('phone')
        college = request.form.get('college')
        selected_events = request.form.getlist('events')
        upi_id = request.form.get('upi_id')
        payment_file = request.files.get('payment_screenshot')

        if not selected_events or len(selected_events) > 3:
            flash("Select at least 1 and at most 3 events.")
            return redirect("/apply")

        if not upi_id or not payment_file:
            flash("Please complete the payment and upload a valid screenshot.")
            return redirect("/apply")

        if not allowed_file(payment_file.filename):
            flash("Only JPG, PNG formats allowed for screenshot.")
            return redirect("/apply")

        with sqlite3.connect(DATABASE) as conn:
            c = conn.cursor()
            c.execute("SELECT * FROM applications WHERE email = ?", (email,))
            if c.fetchone():
                flash("You've already registered with this email!")
                return redirect("/apply")

        # Save screenshot
        filename = secure_filename(f"{email}_{payment_file.filename}")
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        payment_file.save(filepath)

        # Event Info
        event_name = ', '.join(selected_events)
        event_date = "April 20, 2025"
        venue = "SMVEC Campus"
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # Insert application
        print("Saving to DB...")
        with sqlite3.connect(DATABASE) as conn:
            c = conn.cursor()
            c.execute('''INSERT INTO applications 
                        (name, email, phone, college, event_name, event_date, venue, timestamp, upi_id, payment_screenshot) 
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                      (name, email, phone, college, event_name, event_date, venue, timestamp, upi_id, filename))
            app_id = c.lastrowid
            conn.commit()

        # Generate ticket PDF
        print("Generating PDF...")
        ticket_path = generate_ticket(name, event_name, event_date, venue)

        # Send confirmation email
        print("Sending email...")
        send_confirmation_email(email, name, event_name, event_date, venue, ticket_path)

        print("Rendering success page.")
        return render_template("success.html", name=name, app_no=app_id, event=event_name)

    return render_template("apply.html")

# ✅ Admin dashboard
@app.route('/admin-secret-dashboard')
def admin_dashboard():
    with sqlite3.connect(DATABASE) as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM visitor_logs ORDER BY timestamp DESC")
        visitor_logs = c.fetchall()
        c.execute("SELECT * FROM applications ORDER BY timestamp DESC")
        applications = c.fetchall()
    return render_template('admin.html', visitor_logs=visitor_logs, applications=applications)

# ✅ Run App
if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
