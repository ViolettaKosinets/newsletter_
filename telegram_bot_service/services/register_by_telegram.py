import httpx

from config.config import USER_SERVICE_URL, INTERNAL_TOKEN


url = f"{USER_SERVICE_URL}/api/register/telegram"
headers = {"X-Internal-Token": INTERNAL_TOKEN, "Host": "localhost"}


async def post_user(user_data: dict) -> str:
    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=user_data, headers=headers)
        response.raise_for_status() 
        return response.json()