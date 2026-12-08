from aiogram.fsm.state import State, StatesGroup


class SearchStates(StatesGroup):
    by_name = State()
    by_ingredients = State()