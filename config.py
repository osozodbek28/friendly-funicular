from dataclasses import dataclass
from typing import Optional
import os

from dotenv import load_dotenv

load_dotenv()


def _require(name: str, value: Optional[str]) -> str:
    if not value:
        raise RuntimeError(f"{name} env o'zgaruvchisi topilmadi. .env faylini tekshiring.")
    return value


def _require_any(name: str, *values: Optional[str]) -> str:
    for value in values:
        if value:
            return value
    raise RuntimeError(f"{name} env o'zgaruvchisi topilmadi. .env faylini tekshiring.")


@dataclass(frozen=True)
class Config:
    BOT_TOKEN: str = _require_any(
        "BOT_TOKEN yoki TELEGRAM_BOT_TOKEN",
        os.getenv("BOT_TOKEN"),
        os.getenv("TELEGRAM_BOT_TOKEN"),
    )

    DB_HOST: str = _require("DB_HOST", os.getenv("DB_HOST"))
    DB_PORT: int = int(os.getenv("DB_PORT", "5432"))
    DB_NAME: str = _require("DB_NAME", os.getenv("DB_NAME"))
    DB_USER: str = _require("DB_USER", os.getenv("DB_USER"))
    DB_PASSWORD: str = _require("DB_PASSWORD", os.getenv("DB_PASSWORD"))

    CARD_NUMBER: str = os.getenv("CARD_NUMBER", "8600 1234 5678 9012")


config = Config()
