CREATE TABLE IF NOT EXISTS events (
    event_id VARCHAR(64) PRIMARY KEY,
    event_time TIMESTAMPTZ NOT NULL,
    user_id VARCHAR(64) NOT NULL,
    session_id VARCHAR(64) NOT NULL,
    event_type VARCHAR(32) NOT NULL,

    device_type VARCHAR(32) NOT NULL,
    country VARCHAR(8) NOT NULL,

    -- page_view fields
    page_url TEXT NULL,
    referrer VARCHAR(128) NULL,

    -- purchase fields
    product_id VARCHAR(64) NULL,
    amount NUMERIC(12, 2) NULL,
    currency VARCHAR(16) NULL,

    -- error fields
    error_code VARCHAR(32) NULL,
    error_message TEXT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_events_event_time
    ON events (event_time);

CREATE INDEX IF NOT EXISTS idx_events_event_type
    ON events (event_type);

CREATE INDEX IF NOT EXISTS idx_events_user_id
    ON events (user_id);

CREATE INDEX IF NOT EXISTS idx_events_session_id
    ON events (session_id);