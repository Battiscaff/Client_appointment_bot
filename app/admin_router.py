from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from app.kb import admin_kb, admin_back_kb
from app.fsm import AdminSG
import db
import config


def admin_change(r : Router, callback_data : str, get_text : str, states, config_key : str, format_l, get_l):
    @r.callback_query(F.data == callback_data, F.from_user.id == config.get_config("ADMIN_ID"))
    async def cpl(call : CallbackQuery, state : FSMContext):
        await state.set_state(states)
        await call.answer()
        await call.message.edit_text(get_text, reply_markup=admin_back_kb)
    @r.message(states, F.from_user.id == config.get_config("ADMIN_ID"), F.text)
    async def cpla(message : Message, state : FSMContext):
        try:
            if format_l(message.text):
                config.set_config(config_key, get_l(message.text))
                await message.answer("Изменения применены!")
                await state.set_state(AdminSG.base)
                db.clear_appointments()
                apps = db.get_appointments()
                await message.answer(f"Админ панель\nСейчас записано: {len(apps)} человек(а)", reply_markup= admin_kb)
            else:
                await message.answer("Неправильный формат ввода")
        except:
            await message.answer("Неправильный формат ввода")

r = Router()

@r.message(Command("admin"), F.from_user.id == config.get_config("ADMIN_ID"))
async def admin(message : Message, state : FSMContext):
    await state.set_state(AdminSG.base)
    db.clear_appointments()
    apps = db.get_appointments()
    await message.answer(f"Админ панель\nСейчас записано: {len(apps)} человек(а)", reply_markup= admin_kb)

@r.callback_query(F.data == "admin_back", F.from_user.id == config.get_config("ADMIN_ID"))
async def admin(call : CallbackQuery, state : FSMContext):
    await state.set_state(AdminSG.base)
    await call.answer()
    db.clear_appointments()
    apps = db.get_appointments()
    await call.message.edit_text(f"Админ панель\nСейчас записано: {len(apps)} человек(а)", reply_markup= admin_kb)

admin_change(r, 
             "change_start_text", 
             "Введите текст приветствия:", 
             AdminSG.change_start_text, 
             "start_text", 
             lambda l: True, 
             lambda l: l)

admin_change(r, 
             "change_portfolio_link", 
             "Введите ссылку (в формате https://example.com):", 
             AdminSG.change_portfolio_link, 
             "PORTFOLIO_URL", 
             lambda l: l.startswith("http://") or l.startswith("https://"), 
             lambda l: l)

admin_change(r, 
             "change_prices_link", 
             "Введите ссылку (в формате https://example.com):", 
             AdminSG.change_prices_link, 
             "PRICES_URL", 
             lambda l: l.startswith("http://") or l.startswith("https://"), 
             lambda l: l)

admin_change(r, 
             "change_mmonth", 
             "Введите число (Максимольный сдвиг по месяцам для записи):", 
             AdminSG.change_mmonth, 
             "MAX_MONTH_APPOINTMENT", 
             lambda l: l.isdigit(), 
             lambda l: round(float(l)))

@r.callback_query(F.data == "change_work_time", F.from_user.id == config.get_config("ADMIN_ID"))
async def cpl(call : CallbackQuery, state : FSMContext):
    await state.set_state(AdminSG.change_work_time)
    await call.answer()
    await call.message.edit_text("Введите 2 целых числа через запятую ('7,23' - т.е. работаете с 7:00 по 23:00):", reply_markup=admin_back_kb)
@r.message(AdminSG.change_work_time, F.from_user.id == config.get_config("ADMIN_ID"), F.text)
async def cpla(message : Message, state : FSMContext):
    try:
        data = message.text.split(",")
        if len(data)==2 and data[0].isdigit() and data[1].isdigit():
            config.set_config("MIN_WORK_TIME", round(int(data[0])))
            config.set_config("MAX_WORK_TIME", round(int(data[1])))
            await message.answer("Изменения применены!")
            await state.set_state(AdminSG.base)
            db.clear_appointments()
            apps = db.get_appointments()
            await message.answer(f"Админ панель\nСейчас записано: {len(apps)} человек(а)", reply_markup= admin_kb)
        else:
            await message.answer("Неправильный формат ввода")
    except:
        await message.answer("Неправильный формат ввода")


@r.callback_query(F.data == "change_holidays", F.from_user.id == config.get_config("ADMIN_ID"))
async def cpl(call : CallbackQuery, state : FSMContext):
    await state.set_state(AdminSG.change_holydays)
    await call.answer()
    await call.message.edit_text("Введите несколько целых чисел через запятую или 0, если работаете без выходных (6,7 - выходные в субботу и воскресенье):", reply_markup=admin_back_kb)
@r.message(AdminSG.change_holydays, F.from_user.id == config.get_config("ADMIN_ID"), F.text)
async def cpla(message : Message, state : FSMContext):
    try:
        data = message.text.split(",")
        o = True
        for i in data:
            data[data.index(i)] = round(float(i))
            if not i.isdigit():
                o = False
        if len(data)<=7 and o:
            config.set_config("HOLYDAYS", data)
            await message.answer("Изменения применены!")
            await state.set_state(AdminSG.base)
            db.clear_appointments()
            apps = db.get_appointments()
            await message.answer(f"Админ панель\nСейчас записано: {len(apps)} человек(а)", reply_markup= admin_kb)
        else:
            await message.answer("Неправильный формат ввода")
    except:
        await message.answer("Неправильный формат ввода")