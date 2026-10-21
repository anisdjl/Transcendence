import inspect
import smtplib
from email.message import EmailMessage

from app.routers.auth import settings
from app.settings import settings


def send_email_password_reset(email_to: str, token: str) -> None:
    reset_url = f"{settings.frontend_url}/reset-password?token={token}"

    msg = EmailMessage()
    msg["Subject"] = "Reset password"
    msg["From"] = settings.email_from
    msg["To"] = email_to

    body = inspect.cleandoc(f"""
		Hello,
		
		A password reset request has been made for your account.
	
		To choose a new password, please click the following link (valid for 15 minutes):
		{reset_url}
	
		If you did not initiate this request, you can safely ignore this email.
	""")

    msg.set_content(body)

<<<<<<< HEAD
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
        server.starttls()
        server.login(settings.smtp_user, settings.smtp_password)
        server.send_message(msg)
=======
	with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
		server.starttls()
		server.login(settings.smtp_user, settings.smtp_password)
		server.send_message(msg)
>>>>>>> main
