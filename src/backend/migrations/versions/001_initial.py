"""Reuse the idempotent initial schema for both new and existing databases."""

from pathlib import Path

from alembic import op

revision = "001_initial"
down_revision = None


def upgrade():
    sql = Path(__file__).resolve().parents[2] / "datasource/migrations/001_initial.sql"
    op.get_bind().exec_driver_sql(sql.read_text(encoding="utf-8"))


def downgrade():
    raise RuntimeError("The initial schema may contain pre-Alembic data. Restore a backup.")
