from app.core.config import get_settings
from app.core.database import init_db


def main() -> None:
    settings = get_settings()
    init_db()
    print("Database initialized.")
    print(f"DATABASE_URL={settings.database_url}")


if __name__ == "__main__":
    main()

