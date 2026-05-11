from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# Клавиатура для админа
admin_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="📰 Новая новость", callback_data="new_news")],
    [InlineKeyboardButton(text="📋 Список новостей", callback_data="list_news")],
    [InlineKeyboardButton(text="🗑 Удалить новость", callback_data="del_news")],
    [InlineKeyboardButton(text="🔄 Переслать", callback_data="re_news")]
])