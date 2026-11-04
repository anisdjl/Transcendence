import inspect
import smtplib
from email.message import EmailMessage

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

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
        server.starttls()
        server.login(settings.smtp_user, settings.smtp_password)
        server.send_message(msg)

def send_email_delete(email_to: str, token: str) -> None:
    delete_url = f"{settings.frontend_url}/delete-data?token={token}"

    msg = EmailMessage()
    msg["Subject"] = "Confirm the permanent deletion of your account and data"
    msg["From"] = settings.email_from
    msg["To"] = email_to

    body = inspect.cleandoc(f"""
		Hello,

        We received a request to permanently delete your account and all associated personal data from our platform in compliance with GDPR.

        WARNING: This action is permanent and cannot be undone. Once confirmed, all your personal information, profile, and history will be completely erased.

        To confirm the permanent deletion, open the following link:
        {delete_url}

        This link will expire in 15 minutes.

        If you did not request this action, please ignore this email. Your account and data remain safe.
	""")

    msg.set_content(body)

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
        server.starttls()
        server.login(settings.smtp_user, settings.smtp_password)
        server.send_message(msg)