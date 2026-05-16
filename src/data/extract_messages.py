"""Extract text messages from a Telegram JSON export.

Filters:
- from_id == "user247122292"
- type == "message"
- no forwarded_from field (excludes channel reposts)
- no via_bot field (excludes bot-sent messages)

Output: src/data/messages.txt, one message per line.
"""

import json
from pathlib import Path

DATA_DIR = Path(__file__).parent
INPUT_FILE = DATA_DIR / "result.json"
OUTPUT_FILE = DATA_DIR / "messages.txt"

TARGET_USER = "user247122292"


def extract_text(text_field: str | list) -> str:
    """Handle both plain-string and structured text_entities payloads."""
    if isinstance(text_field, str):
        return text_field
    parts: list[str] = []
    for part in text_field:
        if isinstance(part, str):
            parts.append(part)
        elif isinstance(part, dict) and part.get("type") == "plain":
            parts.append(part.get("text", ""))
    return "".join(parts)


def main() -> None:
    with INPUT_FILE.open(encoding="utf-8") as f:
        data = json.load(f)

    messages = data.get("messages", [])
    collected: list[str] = []

    for msg in messages:
        if msg.get("type") != "message":
            continue
        if msg.get("from_id") != TARGET_USER:
            continue
        if "forwarded_from" in msg:
            continue
        if "via_bot" in msg:
            continue

        text = extract_text(msg.get("text", "")).strip()
        if not text:
            continue

        # Replace newlines inside a single message with a space so each line
        # in the output file is exactly one message.
        text = text.replace("\n", " ")
        collected.append(text)

    OUTPUT_FILE.write_text("\n".join(collected), encoding="utf-8")
    print(f"Extracted {len(collected)} messages → {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
