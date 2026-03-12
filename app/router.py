from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from app.kb import menu_kb, date_chose_kb, time_chose_kb, commit_kb
from app.fsm import AppointSG
import db
import config

r = Router()

@r.message(CommandStart())
async def start(message : Message, state : FSMContext):
    await state.clear()
    kb = await menu_kb()
    await message.answer(config.get_config("start_text"),reply_markup=kb)

@r.callback_query(F.data == "menu")
async def menu(call : CallbackQuery, state : FSMContext):
    await state.clear()
    await call.answer()
    kb = await menu_kb()
    await call.message.edit_text(config.get_config("start_text"),reply_markup=kb)

@r.callback_query(F.data == "appoint")
async def appoint(call : CallbackQuery, state : FSMContext):
    await call.answer()
    await state.clear()
    await state.set_state(AppointSG.date)
    await state.update_data(month_offset = 0)
    kb = await date_chose_kb(0)
    await call.message.edit_text(text = "Выберите дату:",reply_markup=kb)

@r.callback_query(F.data == "appoint_month_left")
async def appoint(call : CallbackQuery, state : FSMContext):
    await call.answer()
    await state.set_state(AppointSG.date)
    data = await state.get_data()
    if data["month_offset"]!=0:
        offset = data["month_offset"]-1
        await state.update_data(month_offset = offset)
        kb = await date_chose_kb(offset)
        await call.message.edit_text(text = "Выберите дату:",reply_markup=kb)

@r.callback_query(F.data == "appoint_month_right")
async def appoint(call : CallbackQuery, state : FSMContext):
    await call.answer()
    await state.set_state(AppointSG.date)
    data = await state.get_data()
    offset = data["month_offset"]+1
    if offset<config.get_config("MAX_MONTH_APPOINTMENT")+1:
        await state.update_data(month_offset = offset)
        kb = await date_chose_kb(offset)
        await call.message.edit_text(text = "Выберите дату:",reply_markup=kb)

@r.callback_query(AppointSG.date,F.data.split(";")[0] == "date")
async def appoint_time(call : CallbackQuery, state : FSMContext):
    await call.answer()
    await state.set_state(AppointSG.time)
    date = call.data.split(";")[1]
    await state.update_data(date = date)
    kb = await time_chose_kb(date)
    await call.message.edit_text("Теперь выберите время:",reply_markup=kb)

@r.callback_query(AppointSG.commit,F.data == "time")
async def appoint_time(call : CallbackQuery, state : FSMContext):
    await call.answer()
    await state.set_state(AppointSG.time)
    data = state.get_data()
    kb = await time_chose_kb(data["date"])
    await call.message.edit_text("Теперь выберите время:",reply_markup=kb)

@r.callback_query(F.data == "time_closed")
async def time_closed(call : CallbackQuery):
    await call.answer("Это время занято!")

@r.callback_query(F.data == "date_closed")
async def date_closed(call : CallbackQuery):
    await call.answer("Этот день - выходной!")

@r.callback_query(AppointSG.time,F.data.split(";")[0] == "time")
async def appoint_commit(call : CallbackQuery, state : FSMContext):
    data = await state.get_data()
    time = call.data.split(";")[1]
    await state.set_state(AppointSG.commit)
    await state.update_data(time = time)
    data = await state.get_data()
    await call.message.edit_text(f"Проверьте данные:\nДата: {data['date']}\nВремя: {data['time']}",reply_markup=commit_kb)

@r.callback_query(AppointSG.commit,F.data == "commit")
async def appoint_commited(call : CallbackQuery, state : FSMContext, bot : Bot):
    await call.answer()
    data = await state.get_data()
    await state.clear()
    await call.message.edit_text(f"Вы успешно записались!\nДата: {data['date']}\nВремя: {data['time']}")
    await bot.send_message(config.get_config("ADMIN_ID"), text= f"У вас новая запись!\nПользователь: @{call.from_user.username}\nДата: {data['date']}\nВремя: {data['time']}")
    db.add_appointment(data["date"],data["time"],call.from_user.username)
    db.clear_appointments()