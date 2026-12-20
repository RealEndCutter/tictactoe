from alembic import context
from sqlalchemy import text

from backend.datasource.database import Base, db_engine
from backend.datasource.model import auth_session_entity, game_entity, user_entity  # noqa: F401


def include_name(name, type_, parent_names):
    # Keep migration history from installations using the original SQL runner.
    return type_ != "table" or name != "schema_migrations"


with db_engine.begin() as connection:
    connection.execute(text("SELECT pg_advisory_xact_lock(hashtext('tictactoe_schema'))"))
    context.configure(
        connection=connection,
        target_metadata=Base.metadata,
        include_name=include_name,
    )
    context.run_migrations()
