-- Cleaned bug table (loaded from data/bugs_clean.csv). Works in PostgreSQL and SQLite.
DROP TABLE IF EXISTS bugs;
CREATE TABLE bugs (
    bug_id          BIGINT PRIMARY KEY,
    title           TEXT,
    priority        VARCHAR(10),
    severity        VARCHAR(20),
    component       VARCHAR(60),
    status          VARCHAR(20),
    resolution      VARCHAR(20),
    created_at      TIMESTAMP,
    resolved_at     TIMESTAMP,
    is_closed       INTEGER,        -- 1 = RESOLVED / VERIFIED / CLOSED
    is_fixed        INTEGER,        -- 1 = closed with resolution FIXED
    opened_date     DATE,
    resolved_date   DATE,
    opened_month    VARCHAR(7),     -- YYYY-MM
    resolved_month  VARCHAR(7),
    resolution_days NUMERIC(10,2),
    age_days        NUMERIC(10,0),  -- only for open bugs, as of snapshot date
    sla_days        INTEGER,
    within_sla      INTEGER         -- only for fixed bugs
);
CREATE INDEX idx_bugs_opened_month ON bugs (opened_month);
CREATE INDEX idx_bugs_resolved_month ON bugs (resolved_month);
CREATE INDEX idx_bugs_component ON bugs (component);

-- PostgreSQL load example (run in psql from the project root):
-- \copy bugs FROM 'data/bugs_clean.csv' WITH (FORMAT csv, HEADER true, NULL '');
