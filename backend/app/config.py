from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    api_key: str = os.getenv("NEXORA_API_KEY", "")
    database_path: str = os.getenv("NEXORA_DATABASE_PATH", "./nexora.db")
    allowed_origins: tuple[str, ...] = tuple(
        item.strip()
        for item in os.getenv(
            "NEXORA_ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:5500"
        ).split(",")
        if item.strip()
    )


settings = Settings()
