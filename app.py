import utils.net
import utils.clients
import utils.http_session
import utils.transport
import utils.session
from flask import Flask, render_template, request, jsonify
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
import requests

app = Flask(__name__, template_folder='template', static_folder='static')

# Configuration: prefer SendGrid (or other transactional API). Fallback to SMTP if configured.
SENDER_EMAIL = os.environ.get("SENDER_EMAIL", "vvinaybadnoriya@gmail.com")
RECIPIENT_EMAIL = os.environ.get("RECIPIENT_EMAIL", SENDER_EMAIL)

# SendGrid API key (recommended when Gmail App Passwords are not available)
SENDGRID_API_KEY = os.environ.get("SENDGRID_API_KEY", "")

# SMTP fallback (not recommended when App Passwords are disabled)
SMTP_PASSWORD = os.environ.get("EMAIL_PASSWORD", "")


def send_via_sendgrid(subject, body_text):
    """Send email using SendGrid Web API v3."""
    if not SENDGRID_API_KEY:
        raise RuntimeError("SENDGRID_API_KEY not configured")

    url = "https://api.sendgrid.com/v3/mail/send"
    headers = {
        "Authorization": f"Bearer {SENDGRID_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "personalizations": [{
            "to": [{"email": RECIPIENT_EMAIL}]
        }],
        "from": {"email": SENDER_EMAIL},
        "subject": subject,
        "content": [{"type": "text/plain", "value": body_text}]
    }
    r = requests.post(url, headers=headers, json=payload, timeout=10)
    if r.status_code >= 400:
        raise RuntimeError(f"SendGrid error: {r.status_code} {r.text}")


def send_via_smtp(subject, body_text):
    """Send email using SMTP (Gmail). May fail when App Passwords are disabled."""
    msg = MIMEMultipart()
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECIPIENT_EMAIL
    msg["Subject"] = subject
    msg.attach(MIMEText(body_text, "plain"))

    server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
    server.login(SENDER_EMAIL, SMTP_PASSWORD)
    server.send_message(msg)
    server.quit()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/send-email", methods=["POST"])
def send_email():
    try:
        data = request.json
        name = data.get("name", "")
        email = data.get("email", "")
        subject = data.get("subject", "")
        message = data.get("message", "")

        # Validate inputs
        if not all([name, email, subject, message]):
            return jsonify({"error": "All fields are required"}), 400

        subject_full = f"Portfolio Contact: {subject}"
        body = f"""
New Contact Message from Your Portfolio

Name: {name}
Email: {email}
Subject: {subject}

Message:
{message}

---
This email was sent from your portfolio website.
        """

        msg = MIMEMultipart()
        msg["From"] = SENDER_EMAIL
        msg["To"] = RECIPIENT_EMAIL
        msg["Subject"] = subject_full
        msg.attach(MIMEText(body, "plain"))

        # Send email via SendGrid or SMTP
        try:
            if SENDGRID_API_KEY:
                send_via_sendgrid(subject_full, body)
                return jsonify({"success": True, "message": "Email sent via SendGrid"}), 200

            # Fallback to SMTP if password provided
            if SMTP_PASSWORD:
                send_via_smtp(subject_full, body)
                return jsonify({"success": True, "message": "Email sent via SMTP"}), 200

            return jsonify({"error": "No email provider configured. Set SENDGRID_API_KEY or EMAIL_PASSWORD."}), 500
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
