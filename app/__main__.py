"""Display the local newsroom foundation."""
from app.config import get_settings
from app.sources import SOURCES


def main() -> None:
    settings = get_settings()
    print("NigerisNewsAgent — local foundation")
    print(f"Briefing: {settings.briefing_hour:02d}:00 ({settings.timezone})")
    print("Primary sources:")
    for source in SOURCES:
        print(f"  {source.name}: {source.website}")


if __name__ == "__main__":
    main()
