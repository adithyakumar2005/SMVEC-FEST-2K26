import smtplib
from email.message import EmailMessage
from fpdf import FPDF
import os
from datetime import datetime

EMAIL_ADDRESS = "smvec2k25@gmail.com"
EMAIL_PASSWORD = "yqsi wecv gfln rfrd"  # App password

def generate_ticket_pdf(name, email, phone, event, application_no):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.set_text_color(40, 40, 40)

    pdf.cell(200, 10, "🎉 SMVEC 2K25 FEST – ENTRY PASS 🎉", ln=True, align="C")
    pdf.ln(10)

    pdf.set_font("Arial", "", 12)
    pdf.cell(200, 10, f"Name: {name}", ln=True)
    pdf.cell(200, 10, f"Email: {email}", ln=True)
    pdf.cell(200, 10, f"Phone: {phone}", ln=True)
    pdf.cell(200, 10, f"Event: {event}", ln=True)
    pdf.cell(200, 10, f"Application Number: {application_no}", ln=True)
    pdf.ln(10)

    pdf.set_font("Arial", "B", 14)
    pdf.cell(200, 10, "🎯 Fest Details", ln=True)
    pdf.set_font("Arial", "", 12)
    pdf.cell(200, 10, "Date: March 25, 2025", ln=True)
    pdf.cell(200, 10, "Venue: SMVEC Campus Auditorium", ln=True)
    pdf.ln(10)

    pdf.set_font("Arial", "B", 14)
    pdf.cell(200, 10, "📜 Rules & Regulations", ln=True)
    pdf.set_font("Arial", "", 11)
    rules = [
        "1. Bring college ID card.",
        "2. Reach 30 minutes before your event.",
        "3. No electronic gadgets allowed unless specified.",
        "4. Respect all event coordinators & volunteers."
    ]
    for rule in rules:
        pdf.cell(200, 8, rule, ln=True)

    file_path = f"tickets/{application_no}.pdf"
    os.makedirs("tickets", exist_ok=True)
    pdf.output(file_path)
    return file_path

def send_confirmation_email(name, email, phone, event, application_no):
    pdf_path = generate_ticket_pdf(name, email, phone, event, application_no)

    msg = EmailMessage()
    msg['Subject'] = "🎫 SMVEC 2K25 Fest - Your Event Ticket"
    msg['From'] = EMAIL_ADDRESS
    msg['To'] = email

    msg.set_content(f"""Hi {name},

You've successfully registered for SMVEC 2K25 Fest under the event '{event}'.

🎟️ Application Number: {application_no}
📍 Venue: SMVEC Campus Auditorium
📅 Date: March 25, 2025

Your Fest Ticket is attached to this mail. Kindly bring it along with your College ID for verification.

— Team SMVEC 2K25 Fest 🎉
""")

    # Attach PDF
    with open(pdf_path, 'rb') as f:
        file_data = f.read()
        msg.add_attachment(file_data, maintype='application', subtype='pdf', filename=os.path.basename(pdf_path))

    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
        smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        smtp.send_message(msg)
