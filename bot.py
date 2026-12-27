import os
import asyncio
import logging
from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.filters import CommandStart
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.exceptions import TelegramBadRequest

# ==== Переменные окружения (Render → Environment) ====
BOT_TOKEN = os.getenv("BOT_TOKEN")
PORT = int(os.getenv("PORT", "8080"))

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# ==== Клавиатуры ====
def main_menu():
    """Главное меню (после /start)"""
    kb = InlineKeyboardBuilder()
    kb.row(InlineKeyboardButton(
        text="⭐ Купить звёзды", callback_data="buy_stars", style="primary"))
    kb.row(InlineKeyboardButton(
        text="👤 Купить физы", callback_data="buy_phys", style="danger"))
    kb.row(InlineKeyboardButton(
        text="💬 Отзывы", url="https://t.me/siavaotziv", style="success"))
    return kb.as_markup()


def reviews_only_menu():
    """Меню внутри карточки товара — только Отзывы (URL)"""
    kb = InlineKeyboardBuilder()
    kb.row(InlineKeyboardButton(
        text="💬 Отзывы", url="https://t.me/siavaotziv", style="success"))
    return kb.as_markup()


# ==== Хендлеры ====
@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "👋 <b>Добро пожаловать в магазин!</b>\n\n"
        "Выбери категорию ниже:",
        parse_mode="HTML",
        reply_markup=main_menu()
    )


@dp.callback_query(F.data == "buy_stars")
async def buy_stars(callback: CallbackQuery):
    try:
        await callback.message.delete()
    except TelegramBadRequest:
        pass

    text = (
        "🤖 <b>Магазин</b>\n\n"
        "⭐ <b>Покупка звёзд</b>\n\n"
        "Для оформления заказа напишите:\n"
        "👉 <a href='https://t.me/xaxili'><b>@xaxili</b></a> 👈\n\n"
        "⚡️ Быстро • Надёжно • 24/7"
    )
    await callback.message.answer(
        text,
        parse_mode="HTML",
        disable_web_page_preview=True,
        reply_markup=reviews_only_menu()
    )
    await callback.answer()


@dp.callback_query(F.data == "buy_phys")
async def buy_phys(callback: CallbackQuery):
    try:
        await callback.message.delete()
    except TelegramBadRequest:
        pass

    text = (
        "🤖 <b>Магазин</b>\n\n"
        "👤 <b>Покупка физов</b>\n\n"
        "Для оформления заказа напишите:\n"
        "👉 <a href='https://t.me/xaxili'><b>@xaxili</b></a> 👈\n\n"
        "⚡️ Быстро • Надёжно • 24/7"
    )
    await callback.message.answer(
        text,
        parse_mode="HTML",
        disable_web_page_preview=True,
        reply_markup=reviews_only_menu()
    )
    await callback.answer()


# ==== Health-check для Render / UptimeRobot ====
async def health(request: web.Request) -> web.Response:
    return web.Response(text="OK", status=200)


def start_web_server():
    app = web.Application()
    app.router.add_get("/", health)
    app.router.add_get("/health", health)
    return web.AppRunner(app)


async def main():
    await bot.delete_webhook(drop_pending_updates=True)

    runner = start_web_server()
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    logging.info(f"Health server on :{PORT}")

    try:
        await dp.start_polling(bot)
    finally:
        await runner.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
