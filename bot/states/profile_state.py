from aiogram.fsm.state import State, StatesGroup

class ProfileState(StatesGroup):
    name = State()
    age = State()
    city = State()
    gender = State()
    looking_for = State()
    photo = State()
    bio = State()
    interests = State()