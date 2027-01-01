-- PostgreSQL 17 migration for the floors 3-4 slice.
-- Prerequisite: the official schema AXIOME-docs/database/schema.sql applied
-- once on an empty database (design DDL, unmodified). This slice reuses its
-- `games` table (snapshot JSONB) and creates no duplicated tables.
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM information_schema.tables
                   WHERE table_name = 'games') THEN
        RAISE EXCEPTION 'official schema missing: apply AXIOME-docs/database/schema.sql first';
    END IF;
END $$;
CREATE INDEX IF NOT EXISTS games_phase_idx ON games (phase);
