from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from core.config.log import logger
from core.redis.redis_utils import get_subscribed_emails
from core.scheduler.email_sender import EmailSender


async def send_bulk_emails(app):
    """Отправляем письма всем получателям из Redis"""
    logger.info("Starting daily email job")
    emails = await get_subscribed_emails(app.redis)
    if not emails:
        logger.info("No subscribed emails found")
        return
    
    email_sender = EmailSender()
    subject = "Daily Newsletter"
    body = "This is your daily newsletter."

    for email in emails:
        await email_sender.send_email(email, subject, body)
    

def init_scheduler(app):
    """Инициализируем и запускаем планировщик"""
    scheduler = AsyncIOScheduler()

    # Запускаем каждый день в 10:30 утра
    scheduler.add_job(
        send_bulk_emails,
        trigger=CronTrigger(hour=17, minute=0),
        args=[app],
        name="daily_email_job"
    )

    scheduler.start()
    return scheduler