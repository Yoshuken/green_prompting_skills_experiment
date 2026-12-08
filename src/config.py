import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent


def read_skill(path: Path) -> str:
    # Read skill file body
    header, _, body = path.read_text(encoding="utf-8").partition("\n---\n")
    instructions = body.strip()
    if not header.startswith("---\n") or not instructions:
        raise ValueError(f"Expected frontmatter and instructions in {path}")
    return instructions


def api_key(name: str) -> str:
    # load .env config path
    load_dotenv(ROOT_DIR / ".env")
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Set {name} in the environment or .env")
    return value
