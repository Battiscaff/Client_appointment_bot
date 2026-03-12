from aiogram.fsm.state import StatesGroup, State

class AppointSG(StatesGroup):
    date = State()
    time = State()
    commit = State()

class AdminSG(StatesGroup):
    base = State()
    change_portfolio_link = State()
    change_start_text = State()
    change_prices_link = State()
    change_mmonth = State()
    change_work_time = State()
    change_holydays = State()