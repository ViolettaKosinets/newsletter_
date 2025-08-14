import httpx
from aiogram import Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from states.auth_states import AuthStates
from services.register_by_telegram import post_user
from services.send_verification_email import send_verification_code


router = Router()


@router.message(Command("authorize"))
async def authorize_command(message: types.Message, state: FSMContext):
    await message.answer("У вас уже есть акканут? (да/нет)")
    await state.set_state(AuthStates.waiting_for_account_confirmation)


@router.message(AuthStates.waiting_for_account_confirmation)
async def handle_account_confirmation(message: types.Message, state: FSMContext):
    if message.text.lower() == "да":
        await message.answer("Пожалуйста, введите вашу почту:")
        await state.set_state(AuthStates.waiting_for_email)
    elif message.text.lower() == "нет":
        await message.answer("Введи желаемый username:")
        await state.set_state(AuthStates.waiting_for_username)
    else:
        await message.answer("Пожалуйста, ответьте 'да' или 'нет'.")


@router.message(AuthStates.waiting_for_email)
async def handle_email(message: types.Message, state: FSMContext):
    email = message.text
    telegram_id = str(message.from_user.id) 
    data = await send_verification_code(email, telegram_id)
    await message.answer(data)


@router.message(AuthStates.waiting_for_username)
async def process_username(message: types.Message, state: FSMContext):
    await state.update_data(username=message.text)
    await message.answer("Пожалуйста, введите ваше имя:")
    await state.set_state(AuthStates.waiting_for_first_name)


@router.message(AuthStates.waiting_for_first_name)
async def process_first_name(message: types.Message, state: FSMContext):
    await state.update_data(first_name=message.text)
    await message.answer("Пожалуйста, введите вашу фамилию:")
    await state.set_state(AuthStates.waiting_for_last_name)

@router.message(AuthStates.waiting_for_last_name)
async def process_last_name(message: types.Message, state: FSMContext):
    await state.update_data(last_name=message.text)
    user_data = await state.get_data()
    
    payload = {
        "username": user_data.get("username"),
        "first_name": user_data.get("first_name"),
        "last_name": user_data.get("last_name"),
        "telegram_id": message.from_user.id
    }

    await state.update_data(payload=payload)

    await message.answer(f"Ваши данные для регистрации: {payload}")
    await message.answer("Верны ли данные? (да/нет)")
    await state.set_state(AuthStates.waiting_for_user_manager_confirmation)


@router.message(AuthStates.waiting_for_user_manager_confirmation)
async def confirm_user_data(message: types.Message, state: FSMContext):
    if message.text.lower() == "да":
        await message.answer("Регистрирую вас...")
        user_data = await state.get_data()
        payload = user_data.get("payload")
        try:
            user_response = await post_user(payload)
            await message.answer(f"Регистрация успешна! Добро пожаловать, {user_response.get('user').get('username')}!")
        except httpx.HTTPStatusError as e:
            await message.answer(f"Ошибка регистрации: {e.response.text}")
        except Exception as e:
            await message.answer(f"Произошла ошибка: {str(e)}")
        await state.clear()
    elif message.text.lower() == "нет":
        await message.answer("Скоро мы добавим возможность изменить данные. А пока просто введите их заново отправив комманду /authorize.")
    else:
        await message.answer("Пожалуйста, ответьте 'да' или 'нет'.")

    await state.clear()