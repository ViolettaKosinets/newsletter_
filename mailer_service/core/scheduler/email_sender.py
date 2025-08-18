import aiosmtplib
import os
import httpx
from urllib.parse import quote
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from core.config.log import logger
from core.config import Settings


INTERNAL_TOKEN = os.getenv("INTERNAL_TOKEN")
BASE_URL = os.getenv("USER_SERVICE_URL")


def build_user_lookup_url(email: str) -> str:
    encoded_email = quote(email) 
    return f"{BASE_URL}/api/user/email/{encoded_email}"


async def get_user_full_name(email: str) -> str:
    url = build_user_lookup_url(email)
    headers = {"X-Internal-Token": INTERNAL_TOKEN, "Host": "localhost"}
    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        return data["full_name"]


def load_email_template(path, body_text: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        template = f.read()
    return template.replace("{{ body }}", body_text)


class EmailSender:
    def __init__(self):
        self.smtp_server = Settings.smtp_server
        self.smtp_port = Settings.smtp_port
        self.smtp_username = Settings.smtp_username
        self.smtp_password = Settings.smtp_password
        self.sender_email = Settings.smtp_sender


    async def send_verification_email(self, recipient: str, code: str, telegram_id: str) -> bool:
        subject = "Email Verification"
        body = f"http://localhost:8001/user/verify_email?email_verification_code={code}&telegram_id={telegram_id}"

        msg = MIMEMultipart("related")
        msg['From'] = self.sender_email
        msg['To'] = recipient
        msg['Subject'] = subject

        template_path = os.path.join("newsletter", "html", "confirmemail.html")
        html = load_email_template(template_path, body)
        msg_text = MIMEText(html, "html")

        msg_alternative = MIMEMultipart("alternative")
        msg_alternative.attach(msg_text)
        msg.attach(msg_alternative)

        try:
            async with aiosmtplib.SMTP(
                hostname=self.smtp_server,
                port=self.smtp_port
            ) as server:
                await server.login(self.smtp_username, self.smtp_password)
                await server.send_message(msg)

            logger.info(f"Verification email sent to {recipient}")
            return True
        except Exception as e:
            logger.error(f"Failed to send verification email to {recipient}: {str(e)}")
            return False


    async def send_daily_email(self, recipient: str) -> bool:
        user_full_name = await get_user_full_name(recipient)

        subject = "Daily Newsletter"
        body = f"С уважением от Newsletter by Vita Kosinets к {user_full_name}"

        """Отправляем письмо одному получателю"""
        msg = MIMEMultipart("related")
        msg['From'] = self.sender_email
        msg['To'] = recipient
        msg['Subject'] = subject

        template_path = os.path.join("newsletter", "html", "template.html")
        html = load_email_template(template_path, body)
        msg_text = MIMEText(html, "html")

        msg_alternative = MIMEMultipart("alternative")
        msg_alternative.attach(msg_text)
        msg.attach(msg_alternative)

        img_path = os.path.join("newsletter", "img", "to_sent.jpg")
        with open(img_path, "rb") as img_file:
            img = MIMEImage(img_file.read())
            img.add_header('Content-ID', '<inline_image>')
            img.add_header('Content-Disposition', 'inline', filename=os.path.basename(img_path))
            msg.attach(img)

        try:
            async with aiosmtplib.SMTP(
                hostname=self.smtp_server,
                port=self.smtp_port
            ) as server:
                await server.login(self.smtp_username, self.smtp_password)
                await server.send_message(msg)

            logger.info(f"Email sent to {recipient}")
            return True
        except Exception as e:
            logger.error(f"Failed to send to {recipient}: {str(e)}")
            return False
        