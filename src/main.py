from dotenv import load_dotenv

load_dotenv()

import os
from contextlib import asynccontextmanager

from aiogram.types import Update
from fastapi import FastAPI, Request, Response

import src.bot as bot_module
from src.bot import bot, dp

WEBHOOK_PATH = "/webhook"


@asynccontextmanager
async def lifespan(app: FastAPI):
    me = await bot.get_me()
    bot_module._bot_id = me.id

    webhook_url = os.environ["WEBHOOK_URL"].rstrip("/") + WEBHOOK_PATH
    await bot.set_webhook(webhook_url)

    yield

    await bot.delete_webhook()
    await bot.session.close()


app = FastAPI(lifespan=lifespan)


@app.post(WEBHOOK_PATH)
async def telegram_webhook(request: Request) -> Response:
    update = Update.model_validate(await request.json(), context={"bot": bot})
    await dp.feed_update(bot=bot, update=update)
    return Response()

