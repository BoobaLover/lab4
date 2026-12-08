import asyncio
import aiohttp

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from config import BOT_TOKEN
from keyboards import (
    get_main_keyboard,
    get_favorite_keyboard,
    get_recipe_keyboard,
    get_settings_keyboard,
    get_confirm_keyboard
)
from api import search_recipes, get_recipe_details
from states import SearchStates
from favorites import add_favorite, get_favorites, clear_favorites


recipes_cache = {}
async def main():
    session = AiohttpSession(proxy="socks5://127.0.0.1:10808")
    bot = Bot(token=BOT_TOKEN, session=session)
    dp = Dispatcher()

    @dp.message(CommandStart())
    async def start(message: Message):
        await message.answer(
            "Привет! Я бот для поиска рецептов. Выбери нужное действие:",
            reply_markup=get_main_keyboard()
        )

    @dp.message(lambda message: message.text == "/menu")
    async def open_main_menu(message: Message):
        await message.answer(
            "Главное меню:",
            reply_markup=get_main_keyboard()
        )
    @dp.message(lambda message: message.text == "🔎 Поиск по названию")
    async def search_by_name(message: Message, state: FSMContext):
        await state.set_state(SearchStates.by_name)
        await message.answer("Напиши название блюда:")

    @dp.message(lambda message: message.text == "🥩 Поиск по ингредиентам")
    async def search_by_ingredients(message: Message, state: FSMContext):
        await state.set_state(SearchStates.by_ingredients)
        await message.answer("Напиши ингредиенты через запятую:")

    @dp.message(SearchStates.by_name)
    async def process_search_by_name(message: Message, state: FSMContext):
        if not message.text:
            return

        await state.clear()

        try:
            result = await search_recipes(message.text)
            recipes = result.get("items", [])

            if not recipes:
                await message.answer("Рецепты не найдены.")
                return

            for recipe in recipes:
                recipes_cache[str(recipe["ID"])] = recipe
                text = (
                    f"🍽 {recipe['Title']}\n"
                    f"⏱ Время: {recipe['TimeLabel']}\n"
                    f"🔥 Калорийность: {recipe['KcalLabel']}\n"
                    f"💰 Стоимость: {recipe['Money']}\n\n"
                    f"{recipe['Desc']}"

                )

                await message.answer(
                    text,
                    reply_markup=get_recipe_keyboard(recipe["ID"])
                )

        except (aiohttp.ClientError, asyncio.TimeoutError):
            await message.answer("Не удалось подключиться к сервису рецептов. Попробуй позже.")

    @dp.message(SearchStates.by_ingredients)
    async def process_search_by_ingredients(message: Message, state: FSMContext):
        if not message.text:
            return

        ingredients = message.text.replace(",", " ").strip()
        await state.clear()

        try:
            result = await search_recipes(ingredients)
            recipes = result.get("items", [])

            if not recipes:
                await message.answer("Рецепты по этим ингредиентам не найдены.")
                return

            await message.answer("Вот что удалось найти:")

            for recipe in recipes:
                recipes_cache[str(recipe["ID"])] = recipe
                text = (
                         f"🍽 {recipe['Title']}\n"
                         f"⏱ Время: {recipe['TimeLabel']}\n"
                         f"🔥 Калории: {recipe['KcalLabel']}\n"
                         f"💰 Стоимость: {recipe['Money']}\n"
                         f"\n{recipe['Desc']}"
                )

                await message.answer(
                    text,
                    reply_markup=get_recipe_keyboard(recipe["ID"])
                )

        except (aiohttp.ClientError, asyncio.TimeoutError):
            await message.answer(
                "Не удалось подключиться к сервису рецептов. Попробуй позже."
            )

    @dp.callback_query(lambda callback: callback.data.startswith("recipe:"))
    async def show_recipe(callback: CallbackQuery):
        recipe_id = callback.data.split(":", 1)[1]

        try:
            recipe = await get_recipe_details(recipe_id)

            ingredients_text = ""

            for ingredient in recipe["ingredients"]:
                amount = ingredient["amount"]
                unit = ingredient["unit"]
                name = ingredient["name"]

                if unit == "g":
                    unit = "г"
                elif unit == "ml":
                    unit = "мл"

                ingredients_text += f"• {name} — {amount} {unit}\n"

            steps_text = ""

            for number, step in enumerate(recipe["steps"], start=1):
                steps_text += f"{number}. {step}\n\n"

            text = (
                f"🍽 {recipe['title']}\n\n"
                f"⏱ Время: {recipe['timeMin']} мин\n"
                f"🔥 Калорийность: {recipe['kcal']:.0f} ккал\n"
                f"🥩 Белки: {recipe['protein']:.1f} г\n"
                f"🧈 Жиры: {recipe['fat']:.1f} г\n"
                f"🍞 Углеводы: {recipe['carb']:.1f} г\n\n"
                f"🛒 ИНГРЕДИЕНТЫ:\n{ingredients_text}\n"
                f"👩‍🍳 ПРИГОТОВЛЕНИЕ:\n{steps_text}"
            )

            await callback.message.answer(
                text,
                reply_markup=get_favorite_keyboard(recipe_id)
            )

            await callback.answer()

        except (aiohttp.ClientError, asyncio.TimeoutError):
            await callback.answer(
                "Не удалось загрузить рецепт. Попробуй позже.",
                show_alert=True
            )

    @dp.callback_query(lambda callback: callback.data.startswith("favorite:"))
    async def add_to_favorites_handler(callback: CallbackQuery):
        recipe_id = callback.data.split(":", 1)[1]

        try:
            recipe = await get_recipe_details(recipe_id)

            added = add_favorite(callback.from_user.id, recipe)

            if added:
                await callback.answer("Полный рецепт добавлен в избранное!")
            else:
                await callback.answer("Этот рецепт уже есть в избранном!")

        except (aiohttp.ClientError, asyncio.TimeoutError):
            await callback.answer(
                "Не удалось сохранить рецепт. Попробуй позже.",
                show_alert=True
            )

    @dp.message(lambda message: message.text == "⚙️ Настройки")
    async def open_settings(message: Message):
        await message.answer(
            "⚙️ Настройки\n\nВыбери действие:",
            reply_markup=get_settings_keyboard()
        )

    @dp.message(lambda message: message.text == "⬅️ Назад")
    async def back_to_main(message: Message):
        await message.answer(
            "Главное меню:",
            reply_markup=get_main_keyboard()
        )

    @dp.message(lambda message: message.text == "🗑 Очистить избранное")
    async def ask_clear_favorites(message: Message):
        await message.answer(
            "Ты действительно хочешь удалить все избранные рецепты?",
            reply_markup=get_confirm_keyboard()
        )

    @dp.callback_query(lambda callback: callback.data == "clear_yes")
    async def confirm_clear_favorites(callback: CallbackQuery):
        cleared = clear_favorites(callback.from_user.id)

        if cleared:
            await callback.message.edit_text("Избранное очищено!")
        else:
            await callback.message.edit_text("Избранное уже пустое.")

        await callback.answer()

    @dp.callback_query(lambda callback: callback.data == "clear_no")
    async def cancel_clear_favorites(callback: CallbackQuery):
        await callback.message.edit_text("Очистка отменена.")
        await callback.answer()

    @dp.message(lambda message: message.text == "⭐ Избранное")
    async def show_favorites(message: Message):
        recipes = get_favorites(message.from_user.id)

        if not recipes:
            await message.answer("У тебя пока нет избранных рецептов.")
            return

        await message.answer("⭐ Твои избранные рецепты:")

        for recipe in recipes:
            title = recipe.get("title", recipe.get("Title", "Без названия"))
            recipe_id = recipe.get("id", recipe.get("ID"))

            time = recipe.get("timeMin", recipe.get("TimeLabel", "не указано"))
            kcal = recipe.get("kcal", recipe.get("KcalLabel", "не указано"))

            if isinstance(time, (int, float)):
                time = f"{time} мин"

            if isinstance(kcal, (int, float)):
                kcal = f"{kcal:.0f} ккал"

            text = (
                f"🍽 {title}\n"
                f"⏱ Время: {time}\n"
                f"🔥 Калорийность: {kcal}"
            )

            await message.answer(
                text,
                reply_markup=get_recipe_keyboard(recipe_id)
            )


    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())