from pathlib import Path

from alembic import command
from alembic.config import Config

from backend.datasource.database import SessionLocal
from backend.datasource.repository.user_repository import UserRepository


def initialize_database() -> None:
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    command.upgrade(config, "head")
    UserRepository(SessionLocal).ensure_computer()


if __name__ == "__main__":
    initialize_database()
