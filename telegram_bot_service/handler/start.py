from aiogram import Router, types
from aiogram.filters import CommandStart


router = Router()


@router.message(CommandStart())
async def start_command(message: types.Message):
    await message.answer("Добро пожаловать в бот рассылки!!! Для того, чтоб продолжить, нажмите /authorize")
