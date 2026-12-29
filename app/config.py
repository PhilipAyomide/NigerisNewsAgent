"""Local application settings."""
from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    timezone: str = "Africa/Lagos"
    briefing_hour: int = 8


def get_settings() -> Settings:
    hour = int(os.environ.get("BRIEFING_HOUR", "8"))
    if not 0 <= hour <= 23:
        raise ValueError("BRIEFING_HOUR must be between 0 and 23")
    return Settings(timezone=os.environ.get("NEWS_TIMEZONE", "Africa/Lagos"), briefing_hour=hour)
