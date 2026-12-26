# 03_data_quality_checks.sql

-- FinPulse: Data Quality Validation Queries
-- Purpose: Identify invalid financial transaction records.
-- Database: PostgreSQL

-- ==========================================
-- DQ001: Missing Transaction Information
-- ==========================================

SELECT
    transaction_id,
    account_id,
    transaction_reference,
    amount,
    transaction_timestamp,
    transaction_status
FROM transactions
WHERE transaction_id IS NULL
   OR account_id IS NULL
   OR transaction_reference IS NULL
   OR amount IS NULL
   OR transaction_timestamp IS NULL
   OR transaction_status IS NULL;


-- ==========================================
-- DQ002: Duplicate Transaction References
-- ==========================================

SELECT
    transaction_id,
    transaction_reference,
    account_id,
    amount,
    transaction_timestamp
FROM transactions
WHERE transaction_reference IN (
    SELECT transaction_reference
    FROM transactions
    GROUP BY transaction_reference
    HAVING COUNT(*) > 1
)
ORDER BY transaction_reference;


-- ==========================================
-- DQ003: Invalid Transaction Amounts
-- ==========================================

SELECT
    transaction_id,
    transaction_reference,
    amount
FROM transactions
WHERE amount <= 0;


-- ==========================================
-- DQ004: Transactions Without Valid Accounts
-- ==========================================

SELECT
    transactions.transaction_id,
    transactions.account_id,
    transactions.transaction_reference
FROM transactions
LEFT JOIN bank_accounts
    ON transactions.account_id = bank_accounts.account_id
WHERE bank_accounts.account_id IS NULL;


-- ==========================================
-- DQ005: Invalid Transaction Statuses
-- ==========================================

SELECT
    transaction_id,
    transaction_reference,
    transaction_status
FROM transactions
WHERE transaction_status IS NULL
   OR transaction_status NOT IN ('SUCCESS', 'FAILED', 'PENDING');