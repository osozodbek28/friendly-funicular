from aiogram.fsm.state import StatesGroup, State


class OrderState(StatesGroup):
    waiting_for_location = State()
    waiting_for_key = State()
