import os
import asyncio
from dotenv import load_dotenv

from app.bot.telegram_bot import BotApp


def main():
    load_dotenv()

    token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN не найден")

    bot = BotApp(token=token)
    asyncio.run(bot.start_bot())


if __name__ == "__main__":
    main()