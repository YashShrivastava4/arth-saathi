-- ArthSaathi SQLite reference schema
-- Generated from the tables created by backend/db.py::init_db().
-- db.py is the authoritative startup implementation; this file is not run by
-- the application and contains no user data or seed INSERT statements.
--
-- This reference preserves actual runtime column order, defaults and constraints.
-- It adds no extra foreign keys or validation beyond the runtime schema.
-- To inspect an empty database, apply this file and then sql/views.sql.
-- Running the app also seeds the four sample personas when the profile table
-- is empty. All *_paise money fields hold integer paise; trend_bps is basis points.
-- PostgreSQL requires a separate, tested migration; this is SQLite DDL only.

-- personas
CREATE TABLE IF NOT EXISTS personas(
        user_id INTEGER PRIMARY KEY, name TEXT, persona TEXT, income_pattern TEXT,
        monthly_income_paise INTEGER, monthly_expense_paise INTEGER, buffer_paise INTEGER,
        dependents INTEGER, land_acres INTEGER, category TEXT,
        is_taxpayer INTEGER, is_disabled INTEGER, language TEXT);

-- assets
CREATE TABLE IF NOT EXISTS assets(
        user_id INTEGER, name TEXT, category TEXT, value_paise INTEGER, trend_bps INTEGER);

-- transactions
CREATE TABLE IF NOT EXISTS transactions(
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, category TEXT, amount_paise INTEGER);

-- gullak
CREATE TABLE IF NOT EXISTS gullak(
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, amount_paise INTEGER, note TEXT);

-- scam_checks
CREATE TABLE IF NOT EXISTS scam_checks(
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, sms_text TEXT,
        risk_score INTEGER, verdict TEXT, language TEXT, status TEXT,
        created_at TEXT DEFAULT (datetime('now')));

-- chat_messages
CREATE TABLE IF NOT EXISTS chat_messages(
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, role TEXT, text TEXT,
        agent TEXT, tool_calls TEXT, citations TEXT, critic_status TEXT, critic_reason TEXT,
        language TEXT, created_at TEXT DEFAULT (datetime('now')), channel TEXT DEFAULT 'chat');

-- auth_identities
CREATE TABLE IF NOT EXISTS auth_identities(
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
        provider TEXT NOT NULL, identifier TEXT NOT NULL UNIQUE,
        verified INTEGER DEFAULT 0, created_at TEXT DEFAULT (datetime('now')));

-- auth_otps
CREATE TABLE IF NOT EXISTS auth_otps(
        id INTEGER PRIMARY KEY AUTOINCREMENT, identifier TEXT NOT NULL,
        otp TEXT NOT NULL, expires_at INTEGER NOT NULL,
        consumed INTEGER DEFAULT 0, created_at TEXT DEFAULT (datetime('now')));

-- user_contexts
CREATE TABLE IF NOT EXISTS user_contexts(
        user_id INTEGER PRIMARY KEY, summary TEXT DEFAULT '',
        last_agent TEXT, last_channel TEXT DEFAULT 'chat',
        updated_at TEXT DEFAULT (datetime('now')));

-- user_documents
CREATE TABLE IF NOT EXISTS user_documents(
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
        doc_type TEXT NOT NULL, filename TEXT NOT NULL, stored_path TEXT NOT NULL,
        content_type TEXT, status TEXT DEFAULT 'uploaded',
        created_at TEXT DEFAULT (datetime('now')), extracted_text TEXT DEFAULT '', extracted_fields TEXT DEFAULT '{}');
