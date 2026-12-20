import os
from pathlib import Path
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.schema import CreateSchema, DropSchema

pytestmark = pytest.mark.skipif(
    not os.getenv("POSTGRES_DB"), reason="Set POSTGRES_DB to run PostgreSQL tests"
)


@pytest.fixture
def database(monkeypatch):
    from backend.datasource.database import db_engine

    schema = f"test_{uuid4().hex}"
    with db_engine.begin() as conn:
        conn.execute(CreateSchema(schema))
    db_engine.dispose()
    monkeypatch.setenv("PGOPTIONS", f"-c search_path={schema}")
    try:
        with db_engine.connect() as conn:
            assert conn.scalar(text("SELECT current_schema()")) == schema
        yield db_engine
    finally:
        db_engine.dispose()
        monkeypatch.undo()
        with db_engine.begin() as conn:
            conn.execute(DropSchema(schema, cascade=True))


@pytest.mark.migration
def test_upgrade_preserves_existing_users(database):
    from backend.datasource.init_db import initialize_database

    sql = Path(__file__).parents[1] / "src/backend/datasource/migrations/001_initial.sql"
    with database.begin() as conn:
        conn.exec_driver_sql(sql.read_text())
        conn.exec_driver_sql("CREATE TABLE schema_migrations (filename TEXT PRIMARY KEY)")
        conn.exec_driver_sql("INSERT INTO schema_migrations VALUES ('001_initial.sql')")
        conn.exec_driver_sql("INSERT INTO users VALUES (gen_random_uuid(), 'alice', 'hash')")
    initialize_database()
    initialize_database()
    with database.connect() as conn:
        assert conn.scalar(text("SELECT password FROM users WHERE login='alice'")) == "hash"
        assert conn.scalar(text("SELECT count(*) FROM users")) == 2
        assert conn.scalar(text("SELECT count(*) FROM alembic_version")) == 1


@pytest.fixture
def client(database, monkeypatch):
    from backend.datasource.init_db import initialize_database
    from backend.di.container import Container

    monkeypatch.setenv("JWT_SECRET_KEY", uuid4().hex)
    initialize_database()
    app = Container().app()
    app.testing = True
    return app.test_client()


def test_login_refresh_and_logout(client):
    credentials = {"login": "alice", "password": "Test-password1"}
    assert client.get("/game/active").status_code == 401
    assert client.post("/auth/sign-up", json=credentials).status_code == 201
    assert client.post("/auth/sign-up", json=credentials).status_code == 400
    tokens = client.post("/auth/sign-in", json=credentials).json
    refresh = {"RefreshToken": tokens["refresh_token"]}
    new = client.post("/auth/refresh", headers=refresh)
    assert new.status_code == 200
    auth = {"Authorization": f"Bearer {new.json['access_token']}"}
    assert client.get("/game/active", headers=auth).status_code == 200
    assert client.post("/auth/logout", headers=auth).status_code == 204
    assert client.get("/game/active", headers=auth).status_code == 401


def test_play_against_computer(client):
    headers = {"X-Auth-Mode": "cookie"}
    credentials = {"login": "bob", "password": "Test-password1"}
    assert client.post("/auth/sign-up", json=credentials, headers=headers).status_code == 201
    game = client.post("/game", json={"sign": 1}, headers=headers)
    assert game.status_code == 201
    path = f"/game/{game.json['id']}"
    board = game.json["board"]
    assert client.post(path, json={"board": board}, headers=headers).status_code == 400
    board[1][1] = 1
    move = client.post(path, json={"board": board}, headers=headers)
    assert move.status_code == 200
    assert move.json["board"][1][1] == 1
    assert sum(row.count(2) for row in move.json["board"]) == 1
    assert client.get(path, headers=headers).json == move.json
