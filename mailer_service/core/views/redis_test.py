from fastapi import APIRouter, Request
from core.redis.redis_utils import REDIS_KEY

router = APIRouter()

@router.get("/health")
async def health_check():
    """Проверка работоспособности сервиса"""
    return {"status": "ok", "service": "mailer"}

@router.get("/subscribed")
async def get_subscribed(request: Request):
    """Получение списка подписанных email (для тестирования)"""
    emails = await request.app.redis.smembers(REDIS_KEY)
    return {"subscribed_emails": sorted(emails)}