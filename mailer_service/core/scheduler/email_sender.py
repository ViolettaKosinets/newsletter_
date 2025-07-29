import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from core.config.log import logger
from core.config import Settings


class EmailSender:
    def __init__(self):
        self.smtp_server = Settings.smtp_server
        self.smtp_port = Settings.smtp_port
        self.smtp_username = Settings.smtp_username
        self.smtp_password = Settings.smtp_password
        self.sender_email = Settings.smtp_sender


    def send_email(self, recipient: str, subject: str, body: str):
        """Отправляем письмо одному получателю"""
        msg = MIMEMultipart()
        msg['From'] = self.sender_email
        msg['To'] = recipient
        msg['Subject'] = subject

        msg.attach(MIMEText(body, 'plain'))

        try:
            with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port) as server:
                    server.login(self.smtp_username, self.smtp_password)
                    server.send_message(msg)
            logger.info(f"Email sent to {recipient}")
        except Exception as e:
            logger.error(f"Failed to send to {recipient}: {str(e)}")