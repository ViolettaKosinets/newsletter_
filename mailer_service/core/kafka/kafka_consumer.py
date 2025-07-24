import os
import asyncio
import json
from aiokafka import AIOKafkaConsumer
from core.redis.redis_utils import process_subscription
from core.config.log import logger


KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS")
KAFKA_TOPIC = os.getenv("KAFKA_TOPIC")


async def consume_kafka_messages(app):
    while True:
        try:
            consumer = AIOKafkaConsumer(
                KAFKA_TOPIC,
                bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
                value_deserializer=lambda v: json.loads(v.decode("utf-8")),
                auto_offset_reset="earliest",
                group_id="mailer-group"
            )
            await consumer.start()
            logger.info(f"Listening to Kafka topic: {KAFKA_TOPIC}")
            async for msg in consumer:
                try:
                    email = msg.value["email"]
                    is_subscribed = msg.value["subscription_status"]
                    logger.info(f"Received message: {email}, subscribed: {is_subscribed}")
                    await process_subscription(
                        email=email,
                        is_subscribed=is_subscribed,
                        redis=app.redis
                    )
                except KeyError:
                    logger.error(f"Invalid message format: {msg.value}")
                except Exception as e:
                    logger.error(f"Processing error: {e}")
        except Exception as e:
            logger.error(f"Kafka connection error: {e}, retrying in 5s...")
            await asyncio.sleep(5)
            