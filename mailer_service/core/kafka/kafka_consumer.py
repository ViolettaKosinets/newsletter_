import asyncio
import json
from aiokafka import AIOKafkaConsumer
from core.redis.redis_utils import process_subscription
from core.config.log import logger
from core.config import settings


async def consume_kafka_messages(app):
    consumer = AIOKafkaConsumer(
        settings.kafka_topic,
        bootstrap_servers=settings.kafka_bootstrap_servers,
        value_deserializer=lambda v: json.loads(v.decode("utf-8")),
        auto_offset_reset="earliest",
        group_id=settings.kafka_group_id,
    )

    try:
        await consumer.start()
        logger.info(f"Listening to Kafka topic: {settings.kafka_topic}")

        async for msg in consumer:
            try:
                email = msg.value["email"]
                is_subscribed = msg.value["subscription_status"]
                logger.info(f"Received message: {email}, subscribed: {is_subscribed}")

                await process_subscription(
                    email=email,
                    is_subscribed=is_subscribed,
                    redis=app.state.redis
                )

            except KeyError:
                logger.exception(f"Invalid message format: {msg.value}")
            except Exception:
                logger.exception("Error while processing message")

    except asyncio.CancelledError:
        logger.info("Kafka consumer task cancelled")
        raise
    except Exception:
        logger.exception("Kafka consumer fatal error")
    finally:
        await consumer.stop()
        logger.info("Kafka consumer stopped")
        