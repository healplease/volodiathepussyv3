"""Tests for src/bot.py — primarily the ShouldRespondInGroup filter."""

from unittest.mock import MagicMock

import pytest

import src.bot as bot_module
from src.bot import ShouldRespondInGroup


def _make_message(text: str | None = None, reply_from_id: int | None = None) -> MagicMock:
    """Build a minimal mock aiogram Message."""
    msg = MagicMock()
    msg.text = text
    msg.caption = None

    if reply_from_id is not None:
        reply = MagicMock()
        reply.from_user = MagicMock()
        reply.from_user.id = reply_from_id
        msg.reply_to_message = reply
    else:
        msg.reply_to_message = None

    return msg


@pytest.fixture(autouse=True)
def reset_bot_id():
    """Reset the module-level _bot_id before and after each test."""
    original = bot_module._bot_id
    yield
    bot_module._bot_id = original


class TestShouldRespondInGroup:
    filt = ShouldRespondInGroup()

    @pytest.mark.asyncio
    async def test_passes_when_starts_with_volodya(self):
        msg = _make_message("Володя, привіт!")
        assert await self.filt(msg) is True

    @pytest.mark.asyncio
    async def test_case_insensitive(self):
        msg = _make_message("ВОЛОДЯ що робиш")
        assert await self.filt(msg) is True

    @pytest.mark.asyncio
    async def test_fails_when_unrelated_text(self):
        msg = _make_message("Привіт всім")
        assert await self.filt(msg) is False

    @pytest.mark.asyncio
    async def test_fails_when_text_is_none(self):
        msg = _make_message(None)
        assert await self.filt(msg) is False

    @pytest.mark.asyncio
    async def test_passes_when_reply_to_bot(self):
        bot_module._bot_id = 12345
        msg = _make_message("ok", reply_from_id=12345)
        assert await self.filt(msg) is True

    @pytest.mark.asyncio
    async def test_fails_when_reply_to_other_user(self):
        bot_module._bot_id = 12345
        msg = _make_message("ok", reply_from_id=99999)
        assert await self.filt(msg) is False

    @pytest.mark.asyncio
    async def test_fails_when_reply_to_bot_but_bot_id_unknown(self):
        bot_module._bot_id = None
        msg = _make_message("ok", reply_from_id=12345)
        assert await self.filt(msg) is False
