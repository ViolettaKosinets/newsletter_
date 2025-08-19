from fastapi import APIRouter, Request
from core.config import settings

router = APIRouter()

@router.get("/health")
async def health_check():
    """Проверка работоспособности сервиса"""
    return {"status": "ok", "service": "mailer"}

@router.get("/subscribed")
async def get_subscribed(request: Request):
    """Получение списка подписанных email (для тестирования)"""
    emails = await request.app.state.redis.smembers(settings.redis_key)
    return {"subscribed_emails": sorted(emails)}