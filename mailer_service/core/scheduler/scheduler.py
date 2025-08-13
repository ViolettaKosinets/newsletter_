from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from pytz import timezone
from datetime import datetime

from core.config.log import logger
from core.redis.redis_utils import get_subscribed_emails
from core.scheduler.email_sender import EmailSender
from core.models import ExecuteLog
from utils.db_session import get_db


async def send_bulk_emails(app):
    """Отправляем письма всем получателям из Redis"""
    logger.info("Starting daily email job")

    session_generator = get_db()
    session = await session_generator.__anext__()

    try:
        emails = await get_subscribed_emails(app.redis)
        if not emails:
            logger.info("No subscribed emails found")
            return
        
        email_sender = EmailSender()

        emails_sent = 0
        for email in emails:
            if await email_sender.send_daily_email(email):
                emails_sent += 1
            else:
                logger.warning(f"Skipped/failed sending email to {email}")
    
        log = ExecuteLog(
            emails_sent=emails_sent,
            execute_time=datetime.now(),
            updated_at=datetime.now()
        )
        session.add(log)
        await session.commit()
        logger.info(f"Logged execution: {emails_sent} emails sent")
    except Exception as e:
        logger.error(f"Critical error in email job: {str(e)}")
        raise
    

def init_scheduler(app):
    """Инициализируем и запускаем планировщик"""
    scheduler = AsyncIOScheduler()

    scheduler.add_job(
        send_bulk_emails,
        trigger=CronTrigger(hour=12, minute=18, timezone=timezone('Europe/Moscow')),
        args=[app],
        name="daily_email_job"
    )

    scheduler.start()
    return scheduler
