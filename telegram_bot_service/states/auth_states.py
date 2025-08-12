from aiogram.fsm.state import State, StatesGroup

class AuthStates(StatesGroup):
    waiting_for_account_confirmation = State()
    waiting_for_username = State()
    waiting_for_first_name = State()
    waiting_for_last_name = State()
    waiting_for_email = State()
    waiting_for_user_manager_confirmation = State()
