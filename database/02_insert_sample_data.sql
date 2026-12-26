
-- =====================================================
-- FINPULSE
-- STEP 10: INSERT SAMPLE FINANCIAL DATA
-- =====================================================


-- 1. INSERT CUSTOMERS

INSERT INTO customers
(customer_id, customer_name, email, phone, city)
VALUES
('C001', 'Rahul Sharma', 'rahul@example.com', '9000000001', 'Mumbai'),
('C002', 'Amit Patel', 'amit@example.com', '9000000002', 'Pune'),
('C003', 'Priya Shah', 'priya@example.com', '9000000003', 'Thane'),
('C004', 'Neha Verma', 'neha@example.com', '9000000004', 'Nashik'),
('C005', 'Karan Mehta', 'karan@example.com', '9000000005', 'Mumbai')
ON CONFLICT DO NOTHING;


-- 2. INSERT BANK ACCOUNTS

INSERT INTO bank_accounts
(account_id, customer_id, bank_name,
 account_number_masked, account_type,
 currency, account_status, opened_at)
VALUES
('ACC001', 'C001', 'HDFC Bank', 'XXXXXX1001',
 'SAVINGS', 'INR', 'ACTIVE', '2024-01-15'),

('ACC002', 'C002', 'ICICI Bank', 'XXXXXX1002',
 'SAVINGS', 'INR', 'ACTIVE', '2024-02-20'),

('ACC003', 'C003', 'SBI', 'XXXXXX1003',
 'CURRENT', 'INR', 'ACTIVE', '2024-03-10'),

('ACC004', 'C004', 'Axis Bank', 'XXXXXX1004',
 'SAVINGS', 'INR', 'ACTIVE', '2024-04-05'),

('ACC005', 'C005', 'Kotak Bank', 'XXXXXX1005',
 'SAVINGS', 'INR', 'ACTIVE', '2024-05-12'),

('ACC006', 'C001', 'ICICI Bank', 'XXXXXX1006',
 'CURRENT', 'INR', 'ACTIVE', '2024-06-18')
ON CONFLICT DO NOTHING;


-- 3. INSERT FINANCIAL TRANSACTIONS

INSERT INTO transactions
(transaction_id, account_id, transaction_reference,
 transaction_type, amount, currency,
 transaction_status, transaction_timestamp, description)
VALUES

('TXN001', 'ACC001', 'REF001', 'DEBIT',
 5000.00, 'INR', 'SUCCESS',
 '2026-12-19 10:00:00+05:30', 'Online payment'),

('TXN002', 'ACC002', 'REF002', 'DEBIT',
 8000.00, 'INR', 'SUCCESS',
 '2026-12-19 10:15:00+05:30', 'Fund transfer'),

('TXN003', 'ACC003', 'REF003', 'CREDIT',
 3000.00, 'INR', 'SUCCESS',
 '2026-12-19 10:30:00+05:30', 'Salary credit'),

('TXN004', 'ACC004', 'REF004', 'DEBIT',
 4500.00, 'INR', 'SUCCESS',
 '2026-12-19 11:00:00+05:30', 'Shopping payment'),

('TXN005', 'ACC005', 'REF005', 'CREDIT',
 12000.00, 'INR', 'SUCCESS',
 '2026-12-19 11:30:00+05:30', 'Business receipt'),

('TXN006', 'ACC006', 'REF006', 'DEBIT',
 2500.00, 'INR', 'SUCCESS',
 '2026-12-19 12:00:00+05:30', 'Utility payment')

ON CONFLICT DO NOTHING;


-- 4. INSERT PAYMENT SYSTEM RECORDS

INSERT INTO payment_records
(payment_id, transaction_reference, payment_provider,
 amount, currency, payment_status, payment_timestamp)
VALUES

-- Correct matching record
('PAY001', 'REF001', 'Razorpay',
 5000.00, 'INR', 'SUCCESS',
 '2026-12-19 10:00:05+05:30'),

-- Amount mismatch: transaction is 8000, payment is 7500
('PAY002', 'REF002', 'PayU',
 7500.00, 'INR', 'SUCCESS',
 '2026-12-19 10:15:05+05:30'),

-- REF003 intentionally missing from payment system

-- Duplicate payment records for REF004
('PAY004', 'REF004', 'Razorpay',
 4500.00, 'INR', 'SUCCESS',
 '2026-12-19 11:00:05+05:30'),

('PAY005', 'REF004', 'Razorpay',
 4500.00, 'INR', 'SUCCESS',
 '2026-12-19 11:00:10+05:30'),

-- REF005 has no payment record

-- Correct matching record
('PAY006', 'REF006', 'PayU',
 2500.00, 'INR', 'SUCCESS',
 '2026-12-19 12:00:05+05:30'),

-- Payment exists but corresponding transaction is missing
('PAY007', 'REF999', 'Razorpay',
 2000.00, 'INR', 'SUCCESS',
 '2026-12-19 12:30:00+05:30')

ON CONFLICT DO NOTHING;


-- 5. INSERT INITIAL INGESTION LOG

INSERT INTO ingestion_logs
(source_name, entity_name,
 records_received, records_inserted,
 records_rejected, execution_status,
 completed_at)
VALUES
('MANUAL_SEED', 'FINANCIAL_SAMPLE_DATA',
 24, 24, 0, 'SUCCESS', CURRENT_TIMESTAMP);


-- =====================================================
-- STEP 10 SAMPLE DATA INSERTION COMPLETED
-- =====================================================
