
-- =====================================================
-- FINPULSE
-- Initial Financial Database Structure
-- Stage 1 | Step 9
-- =====================================================


-- 1. CUSTOMERS TABLE
CREATE TABLE IF NOT EXISTS customers (

    customer_id VARCHAR(20) PRIMARY KEY,

    customer_name VARCHAR(100) NOT NULL,

    email VARCHAR(150) UNIQUE,

    phone VARCHAR(20),

    city VARCHAR(100),

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP

);


-- 2. BANK ACCOUNTS TABLE
CREATE TABLE IF NOT EXISTS bank_accounts (

    account_id VARCHAR(30) PRIMARY KEY,

    customer_id VARCHAR(20) NOT NULL,

    bank_name VARCHAR(100) NOT NULL,

    account_number_masked VARCHAR(20),

    account_type VARCHAR(30),

    currency CHAR(3) DEFAULT 'INR',

    account_status VARCHAR(20) DEFAULT 'ACTIVE',

    opened_at DATE,

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_bank_accounts_customer
        FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),

    CONSTRAINT chk_account_status
        CHECK (account_status IN ('ACTIVE', 'INACTIVE', 'CLOSED'))

);


-- 3. TRANSACTIONS TABLE
CREATE TABLE IF NOT EXISTS transactions (

    transaction_id VARCHAR(30) PRIMARY KEY,

    account_id VARCHAR(30) NOT NULL,

    transaction_reference VARCHAR(50) NOT NULL UNIQUE,

    transaction_type VARCHAR(20) NOT NULL,

    amount NUMERIC(18,2) NOT NULL,

    currency CHAR(3) DEFAULT 'INR',

    transaction_status VARCHAR(20) DEFAULT 'SUCCESS',

    transaction_timestamp TIMESTAMPTZ NOT NULL,

    description VARCHAR(255),

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_transactions_account
        FOREIGN KEY (account_id)
        REFERENCES bank_accounts(account_id),

    CONSTRAINT chk_transaction_type
        CHECK (transaction_type IN ('CREDIT', 'DEBIT')),

    CONSTRAINT chk_transaction_amount
        CHECK (amount > 0),

    CONSTRAINT chk_transaction_status
        CHECK (transaction_status IN ('SUCCESS', 'FAILED', 'PENDING'))

);


-- 4. PAYMENT RECORDS TABLE
CREATE TABLE IF NOT EXISTS payment_records (

    payment_id VARCHAR(30) PRIMARY KEY,

    transaction_reference VARCHAR(50) NOT NULL,

    payment_provider VARCHAR(100),

    amount NUMERIC(18,2) NOT NULL,

    currency CHAR(3) DEFAULT 'INR',

    payment_status VARCHAR(20),

    payment_timestamp TIMESTAMPTZ,

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_payment_amount
        CHECK (amount > 0),

    CONSTRAINT chk_payment_status
        CHECK (payment_status IN ('SUCCESS', 'FAILED', 'PENDING'))

);


-- 5. INGESTION LOGS TABLE
CREATE TABLE IF NOT EXISTS ingestion_logs (

    log_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    source_name VARCHAR(100) NOT NULL,

    entity_name VARCHAR(100) NOT NULL,

    started_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    completed_at TIMESTAMPTZ,

    records_received INTEGER DEFAULT 0,

    records_inserted INTEGER DEFAULT 0,

    records_rejected INTEGER DEFAULT 0,

    execution_status VARCHAR(20) DEFAULT 'RUNNING',

    error_message TEXT,

    CONSTRAINT chk_ingestion_status
        CHECK (execution_status IN ('RUNNING', 'SUCCESS', 'FAILED')),

    CONSTRAINT chk_ingestion_counts
        CHECK (
            records_received >= 0
            AND records_inserted >= 0
            AND records_rejected >= 0
        )

);


-- =====================================================
-- FINPULSE DATABASE TABLE CREATION COMPLETED
-- =====================================================
