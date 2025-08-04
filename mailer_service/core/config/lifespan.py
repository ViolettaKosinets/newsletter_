import os
import asyncio
from contextlib import asynccontextmanager
from redis.asyncio import Redis
from core.kafka.kafka_consumer import consume_kafka_messages
from core.config.log import logger
from core.scheduler.scheduler import init_scheduler


# Конфигурация из переменных окружения
REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = int(os.getenv("REDIS_PORT"))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD")

@asynccontextmanager
async def lifespan(app):
    app.redis = Redis(
        host=REDIS_HOST,
        port=REDIS_PORT,
        password=REDIS_PASSWORD,
        decode_responses=True
    )
    
    try:
        await app.redis.ping()
        logger.info("Connected to Redis")
    except Exception as e:
        logger.error(f"Redis connection error: {e}")
        raise

    app.kafka_task = asyncio.create_task(consume_kafka_messages(app))
    logger.info("Kafka consumer started")

    try:
        app.scheduler = init_scheduler(app)
        logger.info("Application started successfully")
    except Exception as e:
        logger.info(f"Failed to start application: {str(e)}")
        raise

    yield

    app.kafka_task.cancel()
    await app.redis.close()
    app.scheduler.shutdown()
    logger.info("Resources cleaned up")