from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_main_keyboard():
    keyboard = [
        [KeyboardButton(text="🔎 Поиск по названию")],
        [KeyboardButton(text="🥩 Поиск по ингредиентам")],
        [KeyboardButton(text="⭐ Избранное")],
        [KeyboardButton(text="⚙️ Настройки")]
    ]

    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True
    )

def get_recipe_keyboard(recipe_id):
    keyboard = [
        [InlineKeyboardButton(
            text="📖 Открыть рецепт",
            callback_data=f"recipe:{recipe_id}"
        )]
    ]

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_favorite_keyboard(recipe_id):
    keyboard = [
        [InlineKeyboardButton(
            text="⭐ Добавить в избранное",
            callback_data=f"favorite:{recipe_id}"
        )]
    ]

    return InlineKeyboardMarkup(inline_keyboard=keyboard)
def get_settings_keyboard():
    keyboard = [
        [KeyboardButton(text="🗑 Очистить избранное")],
        [KeyboardButton(text="⬅️ Назад")]
    ]

    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True
    )


def get_confirm_keyboard():
    keyboard = [
        [
            InlineKeyboardButton(text="Да, очистить", callback_data="clear_yes"),
            InlineKeyboardButton(text="Отмена", callback_data="clear_no")
        ]
    ]

    return InlineKeyboardMarkup(inline_keyboard=keyboard)