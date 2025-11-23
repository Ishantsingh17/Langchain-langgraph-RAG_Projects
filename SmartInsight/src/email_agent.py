import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from src.config import EMAIL_USER, EMAIL_APP_PASSWORD, SMTP_SERVER, SMTP_PORT

def create_email_draft(to_email, subject, body):
    """Creates an email draft as a MIME object."""
    msg = MIMEMultipart()
    msg["From"] = EMAIL_USER
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))
    return msg

def send_email(draft):
    """Connects to the SMTP server and sends the email."""
    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()  # Enable security
            server.login(EMAIL_USER, EMAIL_APP_PASSWORD)
            server.send_message(draft)
        return True, "Email sent successfully!"
    except Exception as e:
        return False, f"Failed to send email: {e}"
