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

# Цены на звёзды
STAR_PACKS = {
    "50": 76,
    "100": 152,
    "150": 228,
    "200": 288,
    "250": 380,
    "500": 775,
}


# ==== Клавиатуры ====
def main_menu():
    kb = InlineKeyboardBuilder()
    kb.row(InlineKeyboardButton(
        text="⭐ Купить звёзды", callback_data="buy_stars", style="primary"))
    kb.row(InlineKeyboardButton(
        text="👤 Купить физы", callback_data="buy_phys", style="danger"))
    kb.row(InlineKeyboardButton(
        text="💬 Отзывы", url="https://t.me/siavaotziv", style="success"))
    return kb.as_markup()


def stars_menu():
    kb = InlineKeyboardBuilder()
    for stars, price in STAR_PACKS.items():
        kb.button(
            text=f"⭐ {stars} - {price}р.",
            callback_data=f"star_{stars}"
        )
    kb.adjust(2)
    kb.row(InlineKeyboardButton(
        text="💬 Отзывы", url="https://t.me/siavaotziv", style="success"))
    return kb.as_markup()


def reviews_only_menu():
    kb = InlineKeyboardBuilder()
    kb.row(InlineKeyboardButton(
        text="💬 Отзывы", url="https://t.me/siavaotziv", style="success"))
    return kb.as_markup()


# ==== Хендлеры ====
@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "👋 <b>Добро пожаловать!</b>\n\n"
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

    await callback.message.answer(
        "⭐ <b>Покупка звёзд</b>\n\n"
        "Выберите нужное количество:",
        parse_mode="HTML",
        reply_markup=stars_menu()
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("star_"))
async def buy_star_pack(callback: CallbackQuery):
    try:
        await callback.message.delete()
    except TelegramBadRequest:
        pass

    stars = callback.data.split("_")[1]
    price = STAR_PACKS.get(stars, 0)

    text = (
        "⭐ <b>Покупка звёзд</b>\n\n"
        f"Количество: <b>{stars} ⭐</b>\n"
        f"Цена: <b>{price}р.</b>\n\n"
        "Напишите:\n"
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
        "👤 <b>Покупка физов</b>\n\n"
        "Напишите:\n"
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
