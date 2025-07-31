import os
from core.config.log import logger


REDIS_KEY = os.getenv("REDIS_KEY")


async def get_subscribed_emails(redis):
    """
    Fetches all subscribed emails from Redis.
    """
    try:
        subscribed_emails = await redis.smembers(REDIS_KEY)
        return list(subscribed_emails)
    except Exception as e:
        logger.error(f"Error fetching subscribed emails: {e}")
        return []


async def process_subscription(email: str, is_subscribed: bool, redis):
    if is_subscribed:
        added = await redis.sadd(REDIS_KEY, email)
        if added:
            logger.info(f"Subscribed: {email}")
        else:
            logger.info(f"Already subscribed: {email}")
    else:
        removed = await redis.srem(REDIS_KEY, email)
        if removed:
            logger.info(f"Unsubscribed: {email}")
        else:
            logger.info(f"Not subscribed: {email}")
