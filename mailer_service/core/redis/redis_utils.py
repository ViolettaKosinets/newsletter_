from core.config.log import logger
from core.config import settings


async def get_subscribed_emails(redis):
    """
    Fetches all subscribed emails from Redis.
    """
    try:
        subscribed_emails = await redis.smembers(settings.redis_key)
        return list(subscribed_emails)
    except Exception as e:
        logger.error(f"Error fetching subscribed emails: {e}")
        return []


async def process_subscription(email: str, is_subscribed: bool, redis):
    try:
        if is_subscribed:
            added = await redis.sadd(settings.redis_key, email)
            if added:
                logger.info(f"Subscribed: {email}")
            else:
                logger.info(f"Already subscribed: {email}")
        else:
            removed = await redis.srem(settings.redis_key, email)
            if removed:
                logger.info(f"Unsubscribed: {email}")
            else:
                logger.info(f"Not subscribed: {email}")
    except Exception as e:
        logger.error(f"Error processing subscription for {email}: {e}")
