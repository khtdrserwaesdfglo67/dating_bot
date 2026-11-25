from aiogram.fsm.state import State, StatesGroup

class MessageSendState(StatesGroup):
    waiting_message = State()