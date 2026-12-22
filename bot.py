# -*- coding: utf-8 -*-
"""
Бот-витрина для Telegram Mini App (магазин пополнений).
Запуск:  pip install aiogram  ->  python bot.py
"""
import asyncio
import json
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, WebAppInfo

# ================== НАСТРОЙКИ ==================
TOKEN = "ВСТАВЬ_ТОКЕН_ОТ_BOTFATHER"
# Ссылка на Mini App (index.html) — только HTTPS!
# Локально: ngrok / cloudflared; на постоянку: GitHub Pages, Vercel или свой VPS.
WEBAPP_URL = "https://ТВОЙ-АДРЕС/index.html"
# ==============================================

logging.basicConfig(level=logging.INFO)
bot = Bot(TOKEN)
dp = Dispatcher()

kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🛒 Открыть магазин", web_app=WebAppInfo(url=WEBAPP_URL))],
        [KeyboardButton(text="🆘 Помощь")],
    ],
    resize_keyboard=True,
)


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Привет! Это витрина магазина пополнений.\n"
        "Нажми кнопку ниже — магазин откроется прямо в Telegram.\n\n"
        "Демо-режим: оплата не подключена, заказы сохраняются локально.",
        reply_markup=kb,
    )


@dp.message(Command("help"))
async def help_cmd(message: Message):
    await message.answer(
        "Как это работает:\n"
        "1. Открой магазин по кнопке.\n"
        "2. Выбери игру и пакет.\n"
        "3. Укажи игровой ID.\n"
        "4. Оплати (после подключения платежей).\n\n"
        "Демо: заказ сохраняется в «Профиле» Mini App и приходит мне сюда."
    )


@dp.message(F.web_app_data)
async def web_app_data(message: Message):
    """Заказ из Mini App приходит сюда, когда пользователь нажал «Пополнить»."""
    try:
        data = json.loads(message.web_app_data.data)
    except Exception:
        await message.answer("Не удалось разобрать заказ :(")
        return
    game = data.get("game", "?")
    pack = data.get("pack", "?")
    uid = data.get("uid", "?")
    price = data.get("price", "?")
    order_id = data.get("id", "?")

    await message.answer(
        f"🧾 Заказ {order_id}\n"
        f"🎮 Игра: {game}\n"
        f"📦 Пакет: {pack} — {price} ₽\n"
        f"🆔 ID: {uid}\n\n"
        "Здесь бэкенд проверяет оплату и отправляет запрос\n"
        "в API пополнений (Midasbuy / агрегатор)."
    )


@dp.message(F.text == "🆘 Помощь")
async def help_btn(message: Message):
    await help_cmd(message)


async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
