# Agent Instructions — volodiathepussyv3

FastAPI-based Telegram bot that generates responses in group chats.  
Stack: **Python 3.13+**, **FastAPI**, **aiogram**, **uvicorn**, managed with **Poetry**.

## Commands

```bash
# Install dependencies
poetry install

# Run dev server
poetry run uvicorn src.main:app --reload

# Lint (ruff)
poetry run ruff check src/ tests/

# Format-check (ruff)
poetry run ruff format --check src/ tests/

# Run tests
poetry run pytest -v

# Add a dependency
poetry add <package>

# Remove a dependency
poetry remove <package>
```

## Code Quality

- **Ruff** is configured in `pyproject.toml` (`[tool.ruff]`). Rules: `E`, `F`, `I` (isort), `UP`. Line length: 100.
- `E402` is suppressed for `src/main.py` and `src/polling.py` — `load_dotenv()` must precede `import src.bot` because `bot.py` reads `BOT_TOKEN` at module import time.
- **pytest-asyncio** is in `asyncio_mode = "auto"` — no `@pytest.mark.asyncio` decorator needed.
- Tests live in `tests/`. Mock aiogram types with `unittest.mock.MagicMock`; avoid importing `Bot` directly (it calls the Telegram API at construction).

## Architecture

- `src/main.py` — FastAPI app entry point (`app` instance). Registers the aiogram webhook router.
- `src/data/` — Runtime/persistent data files. **Do not read these files directly; ask the user for context.**
- `.env` — Secrets and config. **Do not read this file; ask the user for context.** Required keys: `BOT_TOKEN`, `WEBHOOK_URL`.

Telegram updates arrive via a **webhook** endpoint registered in FastAPI. aiogram handles routing, filters, and handler dispatch. Responses are generated inside aiogram handlers and sent back via the Bot API.

## Key Conventions

- All async — use `async def` for handlers and any I/O.
- Load settings from environment variables (via `.env`). Never hardcode tokens or URLs.
- `src/data/` stores bot state/data; treat its contents as sensitive and opaque unless the user describes them.
- The entry point for `uvicorn` is always `src.main:app`.

## Git Workflow

- You **may**: check status/log, create/switch branches, pull, merge, resolve conflicts.
- You **must not**: push commits — developers do this themselves.
