
-- =====================================================
-- FINPULSE - STEP 14
-- DATA QUALITY AUDIT TABLES
-- =====================================================


-- TABLE 1: STORE EACH QUALITY ENGINE EXECUTION

CREATE TABLE IF NOT EXISTS data_quality_runs (

    run_id UUID PRIMARY KEY,

    started_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    total_checks INTEGER NOT NULL,

    passed_checks INTEGER NOT NULL,

    failed_checks INTEGER NOT NULL,

    total_issues INTEGER NOT NULL,

    overall_status VARCHAR(20) NOT NULL

);


-- TABLE 2: STORE INDIVIDUAL VALIDATION RESULTS

CREATE TABLE IF NOT EXISTS data_quality_results (

    result_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    run_id UUID NOT NULL,

    rule_id VARCHAR(20) NOT NULL,

    rule_name VARCHAR(150) NOT NULL,

    invalid_records INTEGER NOT NULL,

    status VARCHAR(20) NOT NULL,

    checked_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_quality_run
        FOREIGN KEY (run_id)
        REFERENCES data_quality_runs(run_id),

    CONSTRAINT unique_run_rule
        UNIQUE (run_id, rule_id)

);


-- INDEX FOR FASTER AUDIT HISTORY SEARCH

CREATE INDEX IF NOT EXISTS idx_quality_runs_started_at
ON data_quality_runs(started_at);

CREATE INDEX IF NOT EXISTS idx_quality_results_run_id
ON data_quality_results(run_id);


-- VERIFY TABLES

SELECT
    table_name
FROM information_schema.tables
WHERE table_schema = 'public'
AND table_name IN (
    'data_quality_runs',
    'data_quality_results'
)
ORDER BY table_name;


-- =====================================================
-- STEP 14 TABLE CREATION COMPLETED
-- =====================================================
