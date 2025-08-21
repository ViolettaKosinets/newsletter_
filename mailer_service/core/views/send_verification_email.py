from fastapi import APIRouter
from core.serializers.schema import VerificationEmailRequest
from core.scheduler.email_sender import EmailSender


router = APIRouter()


@router.post("/send_verification_email", response_model=dict)
async def test_email_job(request: VerificationEmailRequest):
    email_sender = EmailSender()

    await email_sender.send_verification_email(request.email, request.verification_code, request.telegram_id)
    return {"message": f"Письмо для подверждения было отправлено на почту {request.email}"}
