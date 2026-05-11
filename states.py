from aiogram.fsm.state import State, StatesGroup

class NewsState(StatesGroup):
    waiting_for_news = State()
    waiting_for_news_id = State()