"""Build a markovify Text model from messages.txt and save it as model.json."""

import json
from pathlib import Path

import markovify

DATA_DIR = Path(__file__).parent
INPUT_FILE = DATA_DIR / "messages.txt"
OUTPUT_FILE = DATA_DIR / "model.json"

# State size: 2 gives coherent short phrases without memorising exact sentences.
STATE_SIZE = 2


def main() -> None:
    text = INPUT_FILE.read_text(encoding="utf-8")
    model = markovify.NewlineText(text, state_size=STATE_SIZE)
    OUTPUT_FILE.write_text(model.to_json(), encoding="utf-8")
    print(f"Model saved → {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
