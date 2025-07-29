from fastapi import APIRouter, Request
from core.scheduler.scheduler import send_bulk_emails


router = APIRouter()


@router.get("/test-email-job")
async def test_email_job(request: Request):
    await send_bulk_emails(request.app)
    return {"status": "Test job executed"}