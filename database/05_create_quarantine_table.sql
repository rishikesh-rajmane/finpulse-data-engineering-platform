
CREATE TABLE IF NOT EXISTS data_quality_quarantine (
    quarantine_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    source_table VARCHAR(100) NOT NULL,
    source_record_id VARCHAR(150) NOT NULL,

    rule_id VARCHAR(20) NOT NULL,
    rule_name VARCHAR(150) NOT NULL,

    record_data JSONB NOT NULL,
    issue_description TEXT NOT NULL,

    detected_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    resolution_status VARCHAR(30) NOT NULL DEFAULT 'OPEN',
    resolved_at TIMESTAMPTZ,

    CONSTRAINT unique_quarantine_issue
        UNIQUE (source_table, source_record_id, rule_id),

    CONSTRAINT valid_resolution_status
        CHECK (
            resolution_status IN (
                'OPEN',
                'UNDER_REVIEW',
                'RESOLVED',
                'REJECTED'
            )
        )
);

CREATE INDEX IF NOT EXISTS idx_quarantine_status
ON data_quality_quarantine(resolution_status);

CREATE INDEX IF NOT EXISTS idx_quarantine_detected_at
ON data_quality_quarantine(detected_at);

CREATE INDEX IF NOT EXISTS idx_quarantine_source_record
ON data_quality_quarantine(source_record_id);
