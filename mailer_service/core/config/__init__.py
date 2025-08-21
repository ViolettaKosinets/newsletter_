import os

class Settings:
    project_name = os.getenv("PROJECT_NAME")
    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = os.getenv("SMTP_PORT")
    smtp_username = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")
    smtp_sender = os.getenv("EMAIL_SENDER")

    redis_host = os.getenv("REDIS_HOST")
    redis_port = int(os.getenv("REDIS_PORT"))
    redis_password = os.getenv("REDIS_PASSWORD")
    redis_key = os.getenv("REDIS_KEY")

    kafka_bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS")
    kafka_topic = os.getenv("KAFKA_TOPIC")
    kafka_group_id = os.getenv("KAFKA_GROUP_ID")

    internal_token = os.getenv("INTERNAL_TOKEN")
    base_url = os.getenv("USER_SERVICE_URL")


settings = Settings()
