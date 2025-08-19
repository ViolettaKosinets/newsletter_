import asyncio
from contextlib import asynccontextmanager
from redis.asyncio import Redis
from core.kafka.kafka_consumer import consume_kafka_messages
from core.config import settings
from core.config.log import logger
from core.scheduler.scheduler import init_scheduler


@asynccontextmanager
async def lifespan(app):
    redis = Redis(
        host=settings.redis_host,
        port=settings.redis_port,
        password=settings.redis_password,
        decode_responses=True
    )
    kafka_task = None
    scheduler = None

    try:
    # Redis
        try:
            await redis.ping()
            logger.info("Connected to Redis")
        except Exception as e:
            logger.error(f"Redis connection error: {e}")
            raise
        app.state.redis = redis

        # Kafka Consumer
        kafka_task = asyncio.create_task(consume_kafka_messages(app))
        app.state.kafka_task = kafka_task
        logger.info("Kafka consumer started")

        # Scheduler
        try:
            scheduler = init_scheduler(app)
            app.state.scheduler = scheduler
            logger.info("Application started successfully")
        except Exception as e:
            logger.info(f"Failed to start application: {str(e)}")
            raise

        yield

    finally:
        if kafka_task:
            kafka_task.cancel()
            await kafka_task

        if redis:
            await redis.close()
            logger.info("Redis connection closed")

        if scheduler:
            scheduler.shutdown()
            logger.info("Scheduler stopped")

        logger.info("Resources cleaned up")
