from pathlib import Path
from pydantic_settings import BaseSettings

# Absolute path to backend/.env — works regardless of where uvicorn is launched.
_ENV_FILE = Path(__file__).resolve().parent.parent.parent / ".env"

# Maximum numbered keys supported: GROQ_API_KEY_1 … GROQ_API_KEY_N
_MAX_KEYS = 10


class Settings(BaseSettings):
    APP_NAME: str = "Autonomous Content Studio"
    APP_VERSION: str = "0.1.0"
    LOG_LEVEL: str = "INFO"

    # Legacy single-key — kept for backward compatibility.
    GROQ_API_KEY: str = ""

    # Numbered keys: GROQ_API_KEY_1 … GROQ_API_KEY_10
    GROQ_API_KEY_1: str = ""
    GROQ_API_KEY_2: str = ""
    GROQ_API_KEY_3: str = ""
    GROQ_API_KEY_4: str = ""
    GROQ_API_KEY_5: str = ""
    GROQ_API_KEY_6: str = ""
    GROQ_API_KEY_7: str = ""
    GROQ_API_KEY_8: str = ""
    GROQ_API_KEY_9: str = ""
    GROQ_API_KEY_10: str = ""

    model_config = {
        "env_file": str(_ENV_FILE),
        "env_file_encoding": "utf-8",
    }

    @property
    def groq_api_keys(self) -> list[str]:
        """
        Return a deduplicated, ordered list of all non-empty Groq API keys.

        Priority order:
          1. GROQ_API_KEY_1 … GROQ_API_KEY_10  (explicit rotation slots)
          2. GROQ_API_KEY                       (legacy fallback, appended last
                                                 only if not already present)
        """
        seen: set[str] = set()
        keys: list[str] = []

        for i in range(1, _MAX_KEYS + 1):
            val = getattr(self, f"GROQ_API_KEY_{i}", "").strip()
            if val and val not in seen:
                seen.add(val)
                keys.append(val)

        legacy = self.GROQ_API_KEY.strip()
        if legacy and legacy not in seen:
            keys.append(legacy)

        return keys


settings = Settings()
