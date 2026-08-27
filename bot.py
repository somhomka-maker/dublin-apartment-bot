import os
import asyncio
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

TOKEN = os.environ["BOT_TOKEN"]

CITY = "Dublin"
CHECK_IN = "05.09.2026"
CHECK_OUT = "08.09.2026"

ADULTS = 2
CHILDREN = [11, 17]

MAX_PRICE = 830

users = set()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    users.add(user_id)

    await update.message.reply_text(
        "🏠 Dublin Apartment Finder\n\n"
        "📍 Dublin\n"
        "📅 05.09.2026 → 08.09.2026\n"
        "🌙 3 ночі\n"
        "👨‍👩‍👧‍👦 2 дорослих + діти 11 і 17 років\n"
        "💶 Максимум €830 за 3 ночі\n\n"
        "🔔 Моніторинг увімкнено.\n\n"
        "/status — параметри пошуку\n"
        "/stop — вимкнути сповіщення"
    )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔎 ПАРАМЕТРИ ПОШУКУ\n\n"
        "📍 Dublin\n"
        "📅 5–8 вересня 2026\n"
        "👨‍👩‍👧‍👦 2 дорослих + 11 і 17 років\n"
        "💶 До €830\n"
        "🏠 Квартири / апартаменти"
    )


async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    users.discard(user_id)

    await update.message.reply_text(
        "🔕 Сповіщення вимкнено.\n"
        "Для повторного ввімкнення натисни /start"
    )


async def check_apartments():
    """
    Тут буде підключене дозволене джерело
    даних про житло.
    """

    return []


async def monitor(context: ContextTypes.DEFAULT_TYPE):

    apartments = await check_apartments()

    for apartment in apartments:

        if apartment["price"] <= MAX_PRICE:

            message = (
                "🚨 НОВЕ ЖИТЛО!\n\n"
                f"🏠 {apartment['name']}\n"
                f"⭐ {apartment['rating']}\n"
                f"💶 €{apartment['price']} за 3 ночі\n\n"
                f"🔗 {apartment['url']}"
            )

            for user_id in users:
                await context.bot.send_message(
                    chat_id=user_id,
                    text=message
                )


def main():

    app = (
        Application
        .builder()
        .token(TOKEN)
        .build()
    )

    app.add_handler(
        CommandHandler("start", start)
    )

    app.add_handler(
        CommandHandler("status", status)
    )

    app.add_handler(
        CommandHandler("stop", stop)
    )

    app.job_queue.run_repeating(
        monitor,
        interval=600,
        first=10
    )

    print("Bot started")

    app.run_polling()


if __name__ == "__main__":
    main()
