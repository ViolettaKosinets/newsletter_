from pydantic import BaseModel, EmailStr


class VerificationEmailRequest(BaseModel):
    email: EmailStr
    verification_code: str
    telegram_id: str
    