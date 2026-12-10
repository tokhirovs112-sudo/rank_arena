-- Rank Arena schema

CREATE TABLE IF NOT EXISTS participants (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,
    rank        INTEGER NOT NULL DEFAULT 1000,
    created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS competitions (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT    NOT NULL,
    description  TEXT    NOT NULL DEFAULT '',
    starts_at    TEXT    NOT NULL DEFAULT '',
    min_rank     INTEGER NOT NULL DEFAULT 0,
    max_rank     INTEGER NOT NULL DEFAULT 0,      -- 0 = no upper limit
    prize_1      INTEGER NOT NULL DEFAULT 100,
    prize_2      INTEGER NOT NULL DEFAULT 60,
    prize_3      INTEGER NOT NULL DEFAULT 30,
    status       TEXT    NOT NULL DEFAULT 'upcoming',  -- upcoming | live | ended
    created_at   TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS competition_entries (
    competition_id  INTEGER NOT NULL,
    participant_id  INTEGER NOT NULL,
    place           INTEGER NOT NULL DEFAULT 0,   -- 0 = not placed yet
    joined_at       TEXT    NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (competition_id, participant_id)
);

-- Every rank change: start rank, awards, penalties.
CREATE TABLE IF NOT EXISTS rank_events (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    participant_id  INTEGER NOT NULL,
    delta           INTEGER NOT NULL,
    kind            TEXT    NOT NULL,             -- start | award | prize | penalty
    reason          TEXT    NOT NULL DEFAULT '',
    competition_id  INTEGER,                      -- NULL = not tied to a competition
    created_at      TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_events_participant ON rank_events(participant_id);
CREATE INDEX IF NOT EXISTS idx_events_created     ON rank_events(created_at);
CREATE INDEX IF NOT EXISTS idx_events_competition ON rank_events(competition_id);
CREATE INDEX IF NOT EXISTS idx_participants_rank  ON participants(rank DESC);
