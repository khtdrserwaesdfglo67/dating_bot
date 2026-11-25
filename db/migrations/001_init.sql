CREATE TABLE IF NOT EXISTS profiles (
    user_id       BIGINT PRIMARY KEY,
    name          TEXT NOT NULL,
    age           INT  NOT NULL,
    city          TEXT NOT NULL,
    gender        TEXT NOT NULL,
    looking_for   TEXT NOT NULL,
    photo_file_id TEXT NOT NULL,
    bio           TEXT,
    interests     TEXT[] NOT NULL DEFAULT '{}',
    is_hidden     BOOLEAN NOT NULL DEFAULT FALSE,
    created_at    TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS reactions (
    id             SERIAL PRIMARY KEY,
    from_user_id   BIGINT NOT NULL,
    to_user_id     BIGINT NOT NULL,
    reaction_type  TEXT NOT NULL,
    message        TEXT,
    created_at     TIMESTAMP DEFAULT NOW(),
    UNIQUE(from_user_id, to_user_id)
);

CREATE TABLE IF NOT EXISTS matches (
    id         SERIAL PRIMARY KEY,
    user1_id   BIGINT NOT NULL,
    user2_id   BIGINT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(user1_id, user2_id)
);

CREATE TABLE IF NOT EXISTS reports (
    id           SERIAL PRIMARY KEY,
    from_user_id BIGINT NOT NULL,
    to_user_id   BIGINT NOT NULL,
    reason       TEXT,
    created_at   TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_reactions_from ON reactions(from_user_id);
CREATE INDEX IF NOT EXISTS idx_reports_to      ON reports(to_user_id);
