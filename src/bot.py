import os
import random
from pathlib import Path

import markovify
from markovify.text import ParamError
from aiogram import Bot, Dispatcher, F
from aiogram.enums import ChatType
from aiogram.filters import Filter
from aiogram.types import Message

bot = Bot(token=os.environ["BOT_TOKEN"])
dp = Dispatcher()

# Populated on startup after fetching bot info
_bot_id: int | None = None

# ---------------------------------------------------------------------------
# Markov model — loaded once at import time
# ---------------------------------------------------------------------------
_MODEL_PATH = Path(__file__).parent / "data" / "model.json"
_markov_model: markovify.Text | None = None

if _MODEL_PATH.exists():
    _markov_model = markovify.Text.from_json(_MODEL_PATH.read_text(encoding="utf-8"))


def _generate_response(trigger_text: str) -> str:
    """Generate a Markov-chain sentence seeded by a random word from *trigger_text*."""
    if _markov_model is None:
        return "..."

    words = [w for w in trigger_text.split() if len(w) > 2]
    random.shuffle(words)

    # Try each candidate word as an init_state seed; fall back to unconstrained.
    for word in words:
        try:
            sentence = _markov_model.make_sentence_with_start(word, strict=False, tries=20)
        except (KeyError, IndexError, ParamError):
            continue
        if sentence:
            return sentence

    sentence = _markov_model.make_sentence(tries=40)
    return sentence or "..."


class ShouldRespondInGroup(Filter):
    """Passes if the message starts with 'Володя' (case-insensitive),
    is a reply to this bot's message, or randomly 1-in-100 chance
    (only when the message does NOT start with 'Володя')."""

    async def __call__(self, message: Message) -> bool:
        text = message.text or message.caption or ""
        if text.lower().startswith("володя"):
            return True
        if message.reply_to_message and message.reply_to_message.from_user:
            return message.reply_to_message.from_user.id == _bot_id
        # 1 in 100 random chance for unprompted responses
        return random.randint(1, 100) == 1


@dp.message(F.chat.type == ChatType.PRIVATE)
async def handle_private(message: Message) -> None:
    trigger = message.text or message.caption or ""
    await message.reply(_generate_response(trigger))


@dp.message(
    F.chat.type.in_({ChatType.GROUP, ChatType.SUPERGROUP}),
    ShouldRespondInGroup(),
)
async def handle_group(message: Message) -> None:
    trigger = message.text or message.caption or ""
    if trigger.lower().startswith("володя"):
        trigger = trigger.split(maxsplit=1)[1] if len(trigger.split(maxsplit=1)) > 1 else ""
    await message.reply(_generate_response(trigger))
