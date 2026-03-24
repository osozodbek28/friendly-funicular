from aiogram.fsm.state import StatesGroup, State


class AdminMessageState(StatesGroup):
    waiting_for_message = State()
