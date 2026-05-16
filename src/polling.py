"""Alternative entry point for local testing via long polling.
Does not require WEBHOOK_URL.

Usage:
    poetry run python -m src.polling
"""

import asyncio

from dotenv import load_dotenv

load_dotenv()

import src.bot as bot_module
from src.bot import bot, dp


async def main() -> None:
    me = await bot.get_me()
    bot_module._bot_id = me.id
    print(f"Starting long polling as @{me.username} (id={me.id})")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
