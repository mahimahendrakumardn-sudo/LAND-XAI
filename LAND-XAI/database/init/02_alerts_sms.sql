-- =============================================================================
-- Module 19: Multi-Temporal Alert & SMS Notification System Migration
-- =============================================================================

-- 1. Alter or extend alerts table with necessary spatial & temporal audit fields
ALTER TABLE alerts ADD COLUMN IF NOT EXISTS message TEXT;
ALTER TABLE alerts ADD COLUMN IF NOT EXISTS latitude NUMERIC(10, 6);
ALTER TABLE alerts ADD COLUMN IF NOT EXISTS longitude NUMERIC(10, 6);
ALTER TABLE alerts ADD COLUMN IF NOT EXISTS affected_area NUMERIC(10, 4);
ALTER TABLE alerts ADD COLUMN IF NOT EXISTS observation_start DATE;
ALTER TABLE alerts ADD COLUMN IF NOT EXISTS observation_end DATE;
ALTER TABLE alerts ADD COLUMN IF NOT EXISTS confidence NUMERIC(5, 4);
ALTER TABLE alerts ADD COLUMN IF NOT EXISTS transformation_event_id INTEGER;
ALTER TABLE alerts ADD COLUMN IF NOT EXISTS hotspot_id INTEGER;
ALTER TABLE alerts ADD COLUMN IF NOT EXISTS fingerprint VARCHAR(128);
ALTER TABLE alerts ADD COLUMN IF NOT EXISTS notification_status VARCHAR DEFAULT 'PENDING';

CREATE INDEX IF NOT EXISTS idx_alerts_fingerprint ON alerts (fingerprint);

-- 2. alert_recipients table
CREATE TABLE IF NOT EXISTS alert_recipients (
    id SERIAL PRIMARY KEY,
    name VARCHAR NOT NULL,
    role VARCHAR NOT NULL,
    phone_number VARCHAR NOT NULL,
    area VARCHAR,
    latitude NUMERIC(10, 6) NOT NULL,
    longitude NUMERIC(10, 6) NOT NULL,
    alert_types JSONB NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    is_demo BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_alert_recipients_active ON alert_recipients (is_active);

-- 3. alert_recipients_map table
CREATE TABLE IF NOT EXISTS alert_recipients_map (
    id SERIAL PRIMARY KEY,
    alert_id INTEGER NOT NULL REFERENCES alerts(id) ON DELETE CASCADE,
    recipient_id INTEGER NOT NULL REFERENCES alert_recipients(id) ON DELETE CASCADE,
    distance_km NUMERIC(8, 3),
    notification_status VARCHAR NOT NULL,
    sent_at TIMESTAMPTZ,
    provider_message_id VARCHAR,
    failure_reason TEXT
);

CREATE INDEX IF NOT EXISTS idx_arm_alert_id ON alert_recipients_map (alert_id);
CREATE INDEX IF NOT EXISTS idx_arm_recipient_id ON alert_recipients_map (recipient_id);

-- 4. sms_notifications table
CREATE TABLE IF NOT EXISTS sms_notifications (
    id SERIAL PRIMARY KEY,
    alert_id INTEGER REFERENCES alerts(id) ON DELETE SET NULL,
    recipient_id INTEGER REFERENCES alert_recipients(id) ON DELETE SET NULL,
    phone_number VARCHAR NOT NULL,
    message TEXT NOT NULL,
    provider VARCHAR NOT NULL,
    status VARCHAR NOT NULL,
    provider_message_id VARCHAR,
    simulated BOOLEAN DEFAULT TRUE,
    sent_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_sms_alert ON sms_notifications (alert_id);
CREATE INDEX IF NOT EXISTS idx_sms_status ON sms_notifications (status);
