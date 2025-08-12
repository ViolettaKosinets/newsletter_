from aiogram import Router, types
from aiogram.filters import CommandStart


router = Router()


@router.message(CommandStart())
async def start_command(message: types.Message):
    await message.answer("Welcome to the bot! Use /authorize to start the authorization process.")
