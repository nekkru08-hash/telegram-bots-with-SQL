# ------------------------------------------------------------------------------------------------------------------------------------------------------------------
# 1
from aiogram import Bot,Dispatcher,F
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton,Message
from aiogram.fsm.state import StatesGroup,State
from aiogram.fsm.context import FSMContext

import os
from dotenv import load_dotenv

from database import connect_db,create_table,add_notes,get_all_notes,delete_by_id

import asyncio

load_dotenv()

bot  = Bot(token=os.getenv('BOT_TOKEN'))
dp = Dispatcher()



#-----------------------------------------------------------------------------------------------------------------------------------------------------------------
# 2
@dp.message(F.text == '/start')
async def start_func(message:Message):
    user = message.from_user
    buttons = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton (text='➕ Добавить'), KeyboardButton (text='📋 Показать')],
            [KeyboardButton (text='🚮 Удалить'),KeyboardButton (text='-----')]
        ],
        resize_keyboard=True
    )
    await message.answer(f'👋 Привет! @{user.first_name} \n Добро пожаловать в наш бот! Выбери нужный раздел в меню ниже 👇', reply_markup=buttons)
# --------------------------------------------------------------------------------
class Addnote(StatesGroup):
    text = State()
    price = State()
    decription = State()
    
class Deletenote(StatesGroup):
    id = State()

@dp.message(F.text == '➕ Добавить')
async def step_one(message:Message, state:FSMContext):
    await message.answer("Plz send  note_text: ")
    await state.set_state(Addnote.text)

@dp.message(Addnote.text)
async def second_func(message:Message, state:FSMContext):
    await state.update_data(note_text = message.text)
    await message.answer("Plz send me price of note: ")
    await state.set_state(Addnote.price)


@dp.message(Addnote.price)
async def second_func(message:Message, state:FSMContext):
    await state.update_data(price = message.text)
    await message.answer("Plz send me description of note: ")
    await state.set_state(Addnote.decription)


@dp.message(Addnote.decription)
async def second_func(message:Message, state:FSMContext):
    await state.update_data(decription = message.text)
    data= await state.get_data()
    result = await add_notes(data['note_text'], float(data['price']), data['decription'])
    if result:
        await message.answer("You just added note!")
    await state.clear()


@dp.message(F.text == '📋 Показать')
async def show_all(message:Message):
    notes = await get_all_notes()
    if not notes:
        await message.answer("U do not have any notes")
        return

    all_notes =""
    for i in notes:
        all_notes+= f' ID: {i['id']} \n your note: {i['note_text']}\n your price:  {i['price']} \n your decs: {i['decription']}\n'
    await message.answer(all_notes)

# -------------------------------------------------------
@dp.message(F.text == '🚮 Удалить')
async def start_delete(message: Message, state: FSMContext):
    notes = await get_all_notes()
    if not notes:
        await message.answer("U do not have any notes for delete")
        return
    all_notes = "Введи ID для удаления:\n"
    for i in notes:
        all_notes += f" ID: {i['id']} \n your note: {i['note_text']}\n your price: {i['price']} \n your decs: {i['decription']}\n\n"
    await message.answer(all_notes)
    await state.set_state(Deletenote.id)


@dp.message(Deletenote.id)
async def delete_notes(message: Message, state: FSMContext):
    deleted = await delete_by_id(int(message.text))
    if deleted:
        await message.answer(f"U deleted {message.text}")
    else:
        await message.answer("not found id for delete")
    await state.clear()

    



async def main():
    print("Bot started")
    await connect_db()
    await create_table()
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())




