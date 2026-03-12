from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
import db
import datetime
import config

async def menu_kb():
    kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="💸Цены",url = config.get_config("PRICES_URL")),
     InlineKeyboardButton(text="🔍Портфолио",url = config.get_config("PORTFOLIO_URL")),],
     [InlineKeyboardButton(text="📆Записаться",callback_data="appoint"),]
    ])

    return kb

commit_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text = "✅ Подтвердить", callback_data="commit")],
    [InlineKeyboardButton(text = "< Назад", callback_data="time")]
])

admin_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text = "Изменить приветствие", callback_data="change_start_text")],
    [InlineKeyboardButton(text = "Изменить ссылку портфолио", callback_data="change_portfolio_link")],
     [InlineKeyboardButton(text = "Изменить ссылку цен", callback_data="change_prices_link")],
     [InlineKeyboardButton(text = "Изменить максимальный месяц записи", callback_data="change_mmonth")],
     [InlineKeyboardButton(text = "Изменить рабочее время", callback_data="change_work_time")],
     [InlineKeyboardButton(text = "Изменить выходные", callback_data="change_holidays")]]

)
admin_back_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text = "< Назад", callback_data="admin_back")]
])

MONTH_LIST = [31,28,31,30,31,30,31,31,30,31,30,31]
async def date_chose_kb(month_offset):
    date = datetime.date.today()
    b = InlineKeyboardBuilder(
    [[InlineKeyboardButton(text="Пн",callback_data="A"),
      InlineKeyboardButton(text="Вт",callback_data="A"),
      InlineKeyboardButton(text="Ср",callback_data="A"),
      InlineKeyboardButton(text="Чт",callback_data="A"),
      InlineKeyboardButton(text="Пт",callback_data="A"),
      InlineKeyboardButton(text="Сб",callback_data="A"),
      InlineKeyboardButton(text="Вс",callback_data="A"),]])
    print(month_offset)

    month = date.month+month_offset
    year = date.year+(month//12)
    if month>12: month = month%12
    days = MONTH_LIST[month-1]
    if date.year%4 == 0 and month==2:
        days = 29
    
    if year == date.year and month == date.month:
        weekday = 1
        for d in range(0,days+1):
            if d<date.day:
                b.add(InlineKeyboardButton(text = "•",
                                        callback_data="A"))
            else:
                if weekday in config.get_config("HOLYDAYS"):
                    b.add(InlineKeyboardButton(text = str(d),
                                        callback_data=f"date_closed"))
                else:
                    b.add(InlineKeyboardButton(text = str(d),
                                            callback_data=f"date;{d}/{month}/{year}")
                    )
            weekday+=1
            if weekday>7:
                weekday = 1
    else:
        weekday = 1
        for d in range(0,days+1):
            if weekday in config.get_config("HOLYDAYS"):
                b.add(InlineKeyboardButton(text = str(d),
                                    callback_data=f"date_closed"))
            else:
                b.add(InlineKeyboardButton(text = str(d),
                                        callback_data=f"date;{d}/{month}/{year}")
                )
            weekday+=1
            if weekday>7:
                weekday = 1
    
    b = b.adjust(7)
    print(f"{year}/{month}")
    b.row(InlineKeyboardButton(text = "<", callback_data="appoint_month_left"),
          InlineKeyboardButton(text = f"{year}/{month}", callback_data="A"),
          InlineKeyboardButton(text = ">", callback_data="appoint_month_right"))
    b.row(InlineKeyboardButton(text = "< Назад", callback_data="menu"))

    return b.as_markup()

async def time_chose_kb(date):
    b = InlineKeyboardBuilder()
    close_times = []
    apps = db.get_appointments()
    for a in apps:
        if a["date"] == date:
            close_times.append(a["time"])

    for t in range(config.get_config("MIN_WORK_TIME"),
                   config.get_config("MAX_WORK_TIME")+1):
        if f"{t}:00" in close_times:
            b.add(
            InlineKeyboardButton(text = f"❌{t}:00",callback_data=f"time_closed")
            )
        else:
            b.add(
                InlineKeyboardButton(text = f"{t}:00",callback_data=f"time;{t}:00")
            )

    b.add(InlineKeyboardButton(text = "< Назад", callback_data="appoint"))

    return b.adjust(1).as_markup()