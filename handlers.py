from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from states import NewsState
from db import add_user, get_all_users, add_news, get_all_news, delete_news
from config import ADMIN_ID
from keyboards import admin_kb

router = Router()

# --- КЛИЕНТСКАЯ ЧАСТЬ ---

# Старт — подписка
@router.message(Command("start"))
async def start(msg: Message):
    add_user(msg.from_user.id)
    await msg.answer(
        "🔔 Добро пожаловать в наш новостной канал!\n"
        "Вы будете получать только важные обновления.\n\n"
        "Чтобы отписаться — просто заблокируйте бота.",
    )

# --- АДМИНКА ---

# Меню админа
@router.message(Command("admin"))
async def admin_panel(msg: Message):
    if msg.from_user.id != ADMIN_ID:
        await msg.answer("У вас нет доступа к админке.")
        return
    
    await msg.answer(
        "🛠 <b>Админ-панель</b>\n\n"
        "Выберите действие:",
        reply_markup=admin_kb,
        parse_mode="HTML"
    )

# 1. Новая новость
@router.callback_query(F.data == "new_news")
async def new_news(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "📰 Отправьте сообщение для рассылки (текст, фото, видео и т.д.)"
    )
    await state.set_state(NewsState.waiting_for_news)

@router.message(NewsState.waiting_for_news)
async def send_news(msg: Message, state: FSMContext):
    # Определяем тип и сохраняем
    if msg.photo:
        media_type = "photo"
        file_id = msg.photo[-1].file_id
        caption = msg.caption
        text_content = None
    elif msg.video:
        media_type = "video"
        file_id = msg.video.file_id
        caption = msg.caption
        text_content = None
    else:
        media_type = "text"
        file_id = None
        caption = None
        text_content = msg.html_text

    # Сохраняем в базу
    add_news(media_type, file_id, caption, text_content)
    
    # Рассылаем
    users = get_all_users()
    sent = 0
    blocked = 0

    for user_id in users:
        try:
            if msg.photo:
                await msg.bot.send_photo(
                    chat_id=user_id,
                    photo=file_id,
                    caption=caption
                )
            elif msg.video:
                await msg.bot.send_video(
                    chat_id=user_id,
                    video=file_id,
                    caption=caption
                )
            else:
                await msg.bot.send_message(
                    chat_id=user_id,
                    text=text_content,
                    parse_mode="HTML"
                )
            sent += 1
        except:
            blocked += 1

    await msg.answer(f"📬 Рассылка создана и отправлена!\n✅ Доставлено: {sent}\n❌ Блокировок: {blocked}")
    await state.clear()

# 2. Список новостей
@router.callback_query(F.data == "list_news")
async def list_news(callback: CallbackQuery):
    news_list = get_all_news()
    
    if not news_list:
        await callback.message.edit_text("📭 Нет ни одной рассылки.")
        return
    
    text = "📋 <b>Последние рассылки:</b>\n\n"
    for news in news_list[:10]:  
        news_id, media_type, caption, text_content, created_at = news
        preview = caption or (text_content[:50] + "..." if text_content else "Без текста")
        text += f"<b>№{news_id}</b> ({media_type}) — {preview}\n⏰ {created_at}\n\n"
    
    await callback.message.edit_text(text, parse_mode="HTML")

# 3. Удалить новость
@router.callback_query(F.data == "del_news")
async def request_news_id(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text("🗑 Введите ID рассылки для удаления:")
    await state.set_state(NewsState.waiting_for_news_id)

@router.message(NewsState.waiting_for_news_id)
async def delete_news_by_id(msg: Message, state: FSMContext):
    try:
        news_id = int(msg.text.strip())
        if delete_news(news_id):
            await msg.answer(f"✅ Рассылка №{news_id} удалена.")
        else:
            await msg.answer(f"❌ Рассылка №{news_id} не найдена.")
    except ValueError:
        await msg.answer("❌ Введите корректный номер (ID).")
    await state.clear()

# 4. Переслать
@router.callback_query(F.data == "re_news")
async def request_forward(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text("🔄 Перешлите сообщение из чата для рассылки.")
    await state.set_state(NewsState.waiting_for_news)