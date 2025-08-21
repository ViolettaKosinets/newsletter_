from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from pytz import timezone
from datetime import datetime

from core.config.log import logger
from core.redis.redis_utils import get_subscribed_emails
from core.scheduler.email_sender import EmailSender
from core.models import ExecuteLog
from utils.db_session import async_session


async def send_bulk_emails(app):
    """Отправляем письма всем получателям из Redis"""
    logger.info("Starting daily email job")

    try:
        emails = await get_subscribed_emails(app.state.redis)
        if not emails:
            logger.info("No subscribed emails found")
            return
        
        email_sender = EmailSender()
        emails_sent = 0
        email_unsent = []
        
        # переписать потом!!!
        for email in emails:
            try:
                await email_sender.send_daily_email(email)
                emails_sent += 1
            except Exception as e:
                email_unsent.append(email)

        async with async_session() as session:
            async with session.begin():
                log = ExecuteLog(
                    emails_sent=emails_sent,
                    execute_at=datetime.now(timezone('Europe/Moscow')),
                    update_at=datetime.now(timezone('Europe/Moscow'))
                )
                session.add(log)

        logger.info(f"Logged execution: {emails_sent} emails sent")
        logger.info(f"Emails unsent: {email_unsent}")

    except Exception as e:
        logger.error(f"Critical error in email job: {str(e)}")
        raise
    

def init_scheduler(app):
    """Инициализируем и запускаем планировщик"""
    scheduler = AsyncIOScheduler()
    scheduler.configure(timezone=timezone('Europe/Moscow'))

    scheduler.add_job(
        send_bulk_emails,
        trigger=CronTrigger(hour=14, minute=54),
        args=[app],
        name="daily_email_job"
    )

    scheduler.start()
    return scheduler
