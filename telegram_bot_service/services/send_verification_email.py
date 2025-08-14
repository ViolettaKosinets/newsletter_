import httpx

from config.config import USER_SERVICE_URL, MAILER_SERVICE_URL, INTERNAL_TOKEN


user_url = f"{USER_SERVICE_URL}/api/user/verification_code"
mailer_url = f"{MAILER_SERVICE_URL}/send_verification_email"
headers = {"X-Internal-Token": INTERNAL_TOKEN, "Host": "localhost"}


async def send_verification_code(email: str, telegram_id: str) -> str:
    async with httpx.AsyncClient() as client:
        user_response = await client.post(user_url, json={'email': email}, headers=headers)
        user_response.raise_for_status()
        user_response_data = user_response.json()

        data = {
            "email": user_response_data.get("email"),
            "verification_code": user_response_data.get("verification_code"),
            "telegram_id": telegram_id
        }

        mailer_response = await client.post(mailer_url, json=data)
        mailer_response.raise_for_status()
        return mailer_response.json().get("message", "Verification email sent successfully.")
        