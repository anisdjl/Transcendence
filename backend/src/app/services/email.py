import inspect
import smtplib
from email.message import EmailMessage

from app.services.vault_client import get_vault_secrets_sync
from app.settings import settings


def send_email_password_reset(email_to: str, token: str) -> None:
    reset_url = f"{settings.frontend_url.rstrip('/')}/reset-password?token={token}"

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
    vault_secrets = get_vault_secrets_sync()
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
        server.starttls()
        server.login(vault_secrets.smtp_user, vault_secrets.smtp_password)
        server.send_message(msg)


def send_email_delete(email_to: str, token: str) -> None:
    delete_url = f"{settings.frontend_url}delete-data?token={token}"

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
        vault_secrets = get_vault_secrets_sync()
        server.login(vault_secrets.smtp_user, vault_secrets.smtp_password)
        server.send_message(msg)


def send_email_confirm_delete(email_to: str) -> None:
    msg = EmailMessage()
    msg["Subject"] = "Your account and personal data have been permanently deleted"
    msg["From"] = settings.email_from
    msg["To"] = email_to

    body = inspect.cleandoc("""
        Hello,

        This email confirms that your account and all associated personal data have been permanently deleted from our platform in compliance with GDPR (Right to Erasure).

        All your personal information, profile data, uploaded files, and interactions have been completely removed from our database.

        Thank you for having been part of our platform.

        Best regards,
        The Team
	""")

    msg.set_content(body)

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
        server.starttls()
        vault_secrets = get_vault_secrets_sync()
        server.login(vault_secrets.smtp_user, vault_secrets.smtp_password)
        server.send_message(msg)


def send_email_export(email_to: str, json_content: str, user_id: int) -> None:
    msg = EmailMessage()
    msg["Subject"] = "Your requested personal data export"
    msg["From"] = settings.email_from
    msg["To"] = email_to

    body = inspect.cleandoc("""
        Hello,

        In accordance with your GDPR request (Right of Access and Data Portability), please find attached a complete copy of your personal data in JSON format.

        If you did not make this request, please contact our support team immediately.

        Best regards,
        The Team
    """)
    msg.set_content(body)

    msg.add_attachment(
        json_content.encode("utf-8"),
        maintype="application",
        subtype="json",
        filename=f"export_gdpr_{user_id}.json",
    )

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as server:
        server.starttls()
        vault_secrets = get_vault_secrets_sync()
        server.login(vault_secrets.smtp_user, vault_secrets.smtp_password)
        server.send_message(msg)


def send_email_staff_acc(email_to: str, username: str, password: str) -> None:
    msg = EmailMessage()
    msg["Subject"] = "Subject: Your Staff Account Credentials"
    msg["From"] = settings.email_from
    msg["To"] = email_to

    body = inspect.cleandoc(f"""
        Hello,

        Your staff account has been successfully created. Here are your login details:

            Username: {username}

            Email: {email_to}

            Password: {password}

        For security reasons, please ensure you change this default password upon your first login.

        Best regards,

        The Team
	""")

    msg.set_content(body)

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
        server.starttls()
        vault_secrets = get_vault_secrets_sync()
        server.login(vault_secrets.smtp_user, vault_secrets.smtp_password)
        server.send_message(msg)

def send_email_welcome(email_to: str, username: str) -> None:
    msg = EmailMessage()
    msg["Subject"] = "Bienvenue sur Transcendance !"
    msg["From"] = settings.email_from
    msg["To"] = email_to

    body = inspect.cleandoc(f"""
        Hello {username},

        Your student account has been successfully created on Transcendance!

        You can now log in and complete your profile to discover internship and work-study
        opportunities.

        See you soon,
        The team
    """)

    msg.set_content(body)

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
        server.starttls()
        vault_secrets = get_vault_secrets_sync()
        server.login(vault_secrets.smtp_user, vault_secrets.smtp_password)
        server.send_message(msg)
