CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY,
    login VARCHAR NOT NULL UNIQUE,
    password VARCHAR NOT NULL
);

CREATE TABLE IF NOT EXISTS games (
    id UUID PRIMARY KEY,
    board INTEGER[][] NOT NULL,
    state VARCHAR NOT NULL,
    player_x_id UUID REFERENCES users (id),
    player_o_id UUID REFERENCES users (id)
);

-- Older installations have games without a known creation time.
ALTER TABLE games ADD COLUMN IF NOT EXISTS created_at TIMESTAMPTZ;

CREATE TABLE IF NOT EXISTS auth_sessions (
    id UUID PRIMARY KEY,
    refresh_id UUID NOT NULL,
    expires_at TIMESTAMPTZ NOT NULL
);
