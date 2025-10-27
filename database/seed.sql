-- Enterprise Loan Management System Seed Data Script

-- Import password hashes (using bcrypt for demo purposes)
-- Note: In production, these would be properly hashed

-- Insert sample users
INSERT INTO users (
    id, email, password_hash, first_name, last_name, phone, role, is_active, is_verified, 
    company_name, business_type, registration_number, tax_id, address, city, state, zip_code, country
) VALUES
    (
        'admin-uuid-001', 'admin@lms.com', '$2b$12$LQv3c1yqBwWHDIOV0G5VDeNgMZJ4AGwQjFhVjMXY2RzHMK8Jw5G2u', 
        'System', 'Administrator', '+1-555-0100', 'admin', true, true,
        NULL, NULL, NULL, NULL, '123 Admin St', 'New York', 'NY', '10001', 'US'
    ),
    (
        'business-uuid-001', 'business@acmecorp.com', '$2b$12$LQv3c1yqBwWHDIOV0G5VDeNgMZJ4AGwQjFhVjMXY2RzHMK8Jw5G2u',
        'John', 'Smith', '+1-555-0101', 'business', true, true,
        'ACME Corporation', 'Technology Services', 'REG123456', 'TAX789012',
        '456 Business Ave', 'San Francisco', 'CA', '94105', 'US'
    ),
    (
        'business-uuid-002', 'contact@techstartup.io', '$2b$12$LQv3c1yqBwWHDIOV0G5VDeNgMZJ4AGwQjFhVjMXY2RzHMK8Jw5G2u',
        'Sarah', 'Johnson', '+1-555-0102', 'business', true, true,
        'Tech Startup Inc', 'Software Development', 'REG234567', 'TAX890123',
        '789 Innovation Blvd', 'Austin', 'TX', '78701', 'US'
    ),
    (
        'individual-uuid-001', 'client@johndoe.com', '$2b$12$LQv3c1yqBwWHDIOV0G5VDeNgMZJ4AGwQjFhVjMXY2RzHMK8Jw5G2u',
        'John', 'Doe', '+1-555-0103', 'individual', true, true,
        NULL, NULL, NULL, NULL, '321 Main St', 'Chicago', 'IL', '60601', 'US'
    ),
    (
        'individual-uuid-002', 'client@janedoe.com', '$2b$12$LQv3c1yqBwWHDIOV0G5VDeNgMZJ4AGwQjFhVjMXY2RzHMK8Jw5G2u',
        'Jane', 'Doe', '+1-555-0104', 'individual', true, true,
        NULL, NULL, NULL, NULL, '654 Oak Street', 'Seattle', 'WA', '98101', 'US'
    ),
    (
        'business-uuid-003', 'owner@localbistro.com', '$2b$12$LQv3c1yqBwWHDIOV0G5VDeNgMZJ4AGwQjFhVjMXY2RzHMK8Jw5G2u',
        'Mike', 'Williams', '+1-555-0105', 'business', true, false,
        'Local Bistro LLC', 'Restaurant', 'REG345678', 'TAX901234',
        '987 Restaurant Row', 'Miami', 'FL', '33101', 'US'
    ),
    (
        'individual-uuid-003', 'freelancer@mikebrown.com', '$2b$12$LQv3c1yqBwWHDIOV0G5VDeNgMZJ4AGwQjFhVjMXY2RzHMK8Jw5G2u',
        'Mike', 'Brown', '+1-555-0106', 'individual', true, true,
        NULL, NULL, NULL, NULL, '147 Creative Lane', 'Denver', 'CO', '80201', 'US'
    )
ON CONFLICT (email) DO NOTHING;

-- Insert sample loan products
INSERT INTO loan_products (
    id, name, description, loan_type, min_amount, max_amount, min_term_months, max_term_months,
    base_interest_rate, processing_fee_percentage, processing_fee_flat, min_credit_score,
    max_debt_to_income_ratio, min_business_age_months, min_annual_revenue,
    requires_collateral, min_collateral_coverage, allows_prepayment, prepayment_penalty,
    supports_co_lending, created_by
) VALUES
    (
        'product-uuid-001', 'Small Business Loan', 'Flexible loan for small businesses with competitive rates', 
        'business', 5000.00, 250000.00, 12, 60, 0.0650, 0.0200, 500.00, 650,
        0.4500, 12, 50000.00, false, NULL, true, 0.0100, true, 'admin-uuid-001'
    ),
    (
        'product-uuid-002', 'Equipment Financing', 'Finance for business equipment and machinery', 
        'equipment', 10000.00, 500000.00, 24, 84, 0.0580, 0.0150, 750.00, 600,
        0.5000, 6, 100000.00, true, 0.8000, true, 0.0050, false, 'admin-uuid-001'
    ),
    (
        'product-uuid-003', 'Working Capital Loan', 'Short-term financing for day-to-day operations', 
        'working_capital', 2500.00, 100000.00, 6, 36, 0.0750, 0.0250, 300.00, 600,
        0.6000, 12, 75000.00, false, NULL, true, 0.0000, true, 'admin-uuid-001'
    ),
    (
        'product-uuid-004', 'Real Estate Bridge Loan', 'Bridge financing for real estate investments', 
        'real_estate', 50000.00, 2000000.00, 6, 24, 0.0800, 0.0100, 1000.00, 700,
        0.4000, 24, 250000.00, true, 0.7000, false, 0.0200, true, 'admin-uuid-001'
    ),
    (
        'product-uuid-005', 'Startup Capital Loan', 'Funding for new business ventures', 
        'startup', 1000.00, 75000.00, 12, 48, 0.0850, 0.0300, 200.00, 650,
        0.5500, 0, 0.00, true, 0.6000, true, 0.0150, false, 'admin-uuid-001'
    ),
    (
        'product-uuid-006', 'Personal Line of Credit', 'Revolving credit line for individuals', 
        'business', 1000.00, 25000.00, 1, 1, 0.1200, 0.0100, 50.00, 600,
        0.7000, 0, 0.00, false, NULL, true, 0.0000, false, 'admin-uuid-001'
    )
ON CONFLICT (id) DO NOTHING;

-- Insert sample loans
INSERT INTO loans (
    id, user_id, loan_product_id, loan_number, principal_amount, interest_rate, loan_term_months,
    loan_type, status, application_date, approval_date, disbursement_date, maturity_date, 
    next_payment_date, total_interest, total_amount, monthly_payment, remaining_balance, 
    amount_paid, credit_score, risk_rating, collateral_value, approved_by, notes
) VALUES
    (
        'loan-uuid-001', 'business-uuid-001', 'product-uuid-001', 'LN2024010001', 50000.00, 0.0650, 36,
        'business', 'active', '2024-01-15', '2024-01-20', '2024-01-25', '2027-01-25',
        '2024-11-25', 3464.28, 53464.28, 1485.12, 42381.56, 11082.72, 720, 0.25, NULL,
        'admin-uuid-001', 'Standard business loan approval'
    ),
    (
        'loan-uuid-002', 'business-uuid-002', 'product-uuid-002', 'LN2024010002', 75000.00, 0.0580, 48,
        'equipment', 'active', '2024-01-18', '2024-01-22', '2024-01-28', '2028-01-28',
        '2024-11-28', 7994.56, 82994.56, 1729.05, 69187.42, 13807.14, 680, 0.30, 95000.00,
        'admin-uuid-001', 'Equipment financing with collateral'
    ),
    (
        'loan-uuid-003', 'individual-uuid-001', 'product-uuid-003', 'LN2024010003', 15000.00, 0.0750, 18,
        'working_capital', 'active', '2024-01-20', '2024-01-24', '2024-01-30', '2025-07-30',
        '2024-11-30', 1402.69, 16402.69, 911.26, 9780.35, 6622.34, 650, 0.45, NULL,
        'admin-uuid-001', 'Working capital for personal projects'
    ),
    (
        'loan-uuid-004', 'business-uuid-003', 'product-uuid-005', 'LN2024010004', 25000.00, 0.0850, 24,
        'startup', 'pending', '2024-02-01', NULL, NULL, NULL, NULL, 0, 0, 0, 25000.00, 0,
        620, 0.65, 30000.00, NULL, 'Startup funding - under review'
    ),
    (
        'loan-uuid-005', 'individual-uuid-002', 'product-uuid-001', 'LN2024010005', 30000.00, 0.0700, 36,
        'business', 'rejected', '2024-02-05', '2024-02-08', NULL, NULL, NULL, 0, 0, 0, 30000.00, 0,
        580, 0.80, NULL, 'admin-uuid-001', 'Credit score below minimum requirement'
    ),
    (
        'loan-uuid-006', 'business-uuid-001', 'product-uuid-004', 'LN2024010006', 200000.00, 0.0800, 12,
        'real_estate', 'disbursed', '2024-02-10', '2024-02-15', '2024-02-20', '2025-02-20',
        '2024-11-20', 8732.64, 208732.64, 17394.39, 175264.18, 24768.46, 750, 0.20, 280000.00,
        'admin-uuid-001', 'Bridge loan for real estate investment'
    ),
    (
        'loan-uuid-007', 'individual-uuid-003', 'product-uuid-006', 'LN2024010007', 10000.00, 0.1200, 1,
        'business', 'active', '2024-02-12', '2024-02-14', '2024-02-16', '2024-03-16',
        '2024-11-16', 120.00, 10120.00, 10120.00, 6789.34, 3330.66, 640, 0.40, NULL,
        'admin-uuid-001', 'Personal line of credit'
    ),
    (
        'loan-uuid-008', 'business-uuid-002', 'product-uuid-003', 'LN2024010008', 45000.00, 0.0750, 24,
        'working_capital', 'active', '2024-02-15', '2024-02-18', '2024-02-22', '2026-02-22',
        '2024-11-22', 4215.06, 49215.06, 2050.63, 38715.29, 10499.77, 710, 0.28, NULL,
        'admin-uuid-001', 'Working capital for tech startup'
    )
ON CONFLICT (id) DO NOTHING;

-- Insert sample repayments for active loans
INSERT INTO repayments (
    id, loan_id, payment_number, due_date, due_amount, principal_amount, interest_amount, 
    status, paid_amount, principal_paid, interest_paid, paid_date, late_fee, late_fee_paid,
    payment_method, transaction_id, notes
) VALUES
    -- Loan 1 repayments (business loan)
    ('repay-uuid-001', 'loan-uuid-001', 1, '2024-02-25', 1485.12, 1215.69, 269.43, 'paid', 1485.12, 1215.69, 269.43, '2024-02-23', 0, 0, 'ACH', 'TX202402230001', 'On-time payment'),
    ('repay-uuid-002', 'loan-uuid-001', 2, '2024-03-25', 1485.12, 1222.38, 262.74, 'paid', 1485.12, 1222.38, 262.74, '2024-03-24', 0, 0, 'ACH', 'TX202403240001', 'On-time payment'),
    ('repay-uuid-003', 'loan-uuid-001', 3, '2024-04-25', 1485.12, 1229.14, 255.98, 'paid', 1485.12, 1229.14, 255.98, '2024-04-25', 0, 0, 'ACH', 'TX202404250001', 'On-time payment'),
    ('repay-uuid-004', 'loan-uuid-001', 4, '2024-05-25', 1485.12, 1235.96, 249.16, 'paid', 1485.12, 1235.96, 249.16, '2024-05-25', 0, 0, 'ACH', 'TX202405250001', 'On-time payment'),
    ('repay-uuid-005', 'loan-uuid-001', 5, '2024-06-25', 1485.12, 1242.86, 242.26, 'paid', 1485.12, 1242.86, 242.26, '2024-06-24', 0, 0, 'ACH', 'TX202406240001', 'On-time payment'),
    ('repay-uuid-006', 'loan-uuid-001', 6, '2024-07-25', 1485.12, 1249.81, 235.31, 'paid', 1485.12, 1249.81, 235.31, '2024-07-25', 0, 0, 'ACH', 'TX202407250001', 'On-time payment'),
    ('repay-uuid-007', 'loan-uuid-001', 7, '2024-08-25', 1485.12, 1256.84, 228.28, 'paid', 1485.12, 1256.84, 228.28, '2024-08-25', 0, 0, 'ACH', 'TX202408250001', 'On-time payment'),
    ('repay-uuid-008', 'loan-uuid-001', 8, '2024-09-25', 1485.12, 1263.93, 221.19, 'paid', 1485.12, 1263.93, 221.19, '2024-09-25', 0, 0, 'ACH', 'TX202409250001', 'On-time payment'),
    ('repay-uuid-009', 'loan-uuid-001', 9, '2024-10-25', 1485.12, 1271.09, 214.03, 'paid', 1485.12, 1271.09, 214.03, '2024-10-25', 0, 0, 'ACH', 'TX202410250001', 'On-time payment'),
    ('repay-uuid-010', 'loan-uuid-001', 10, '2024-11-25', 1485.12, 1278.32, 206.80, 'pending', 0, 0, 0, NULL, 0, 0, NULL, NULL, NULL),
    
    -- Loan 2 repayments (equipment loan)
    ('repay-uuid-011', 'loan-uuid-002', 1, '2024-02-28', 1729.05, 1366.67, 362.38, 'paid', 1729.05, 1366.67, 362.38, '2024-02-27', 0, 0, 'Wire', 'TX202402270001', 'On-time payment'),
    ('repay-uuid-012', 'loan-uuid-002', 2, '2024-03-28', 1729.05, 1373.28, 355.77, 'paid', 1729.05, 1373.28, 355.77, '2024-03-28', 0, 0, 'Wire', 'TX202403280001', 'On-time payment'),
    ('repay-uuid-013', 'loan-uuid-002', 3, '2024-04-28', 1729.05, 1379.94, 349.11, 'paid', 1729.05, 1379.94, 349.11, '2024-04-28', 0, 0, 'Wire', 'TX202404280001', 'On-time payment'),
    ('repay-uuid-014', 'loan-uuid-002', 4, '2024-05-28', 1729.05, 1386.65, 342.40, 'paid', 1729.05, 1386.65, 342.40, '2024-05-27', 0, 0, 'Wire', 'TX202405270001', 'On-time payment'),
    ('repay-uuid-015', 'loan-uuid-002', 5, '2024-06-28', 1729.05, 1393.41, 335.64, 'paid', 1729.05, 1393.41, 335.64, '2024-06-28', 0, 0, 'Wire', 'TX202406280001', 'On-time payment'),
    ('repay-uuid-016', 'loan-uuid-002', 6, '2024-07-28', 1729.05, 1400.22, 328.83, 'paid', 1729.05, 1400.22, 328.83, '2024-07-28', 0, 0, 'Wire', 'TX202407280001', 'On-time payment'),
    ('repay-uuid-017', 'loan-uuid-002', 7, '2024-08-28', 1729.05, 1407.08, 321.97, 'paid', 1729.05, 1407.08, 321.97, '2024-08-28', 0, 0, 'Wire', 'TX202408280001', 'On-time payment'),
    ('repay-uuid-018', 'loan-uuid-002', 8, '2024-09-28', 1729.05, 1414.00, 315.05, 'paid', 1729.05, 1414.00, 315.05, '2024-09-28', 0, 0, 'Wire', 'TX202409280001', 'On-time payment'),
    ('repay-uuid-019', 'loan-uuid-002', 9, '2024-10-28', 1729.05, 1420.97, 308.08, 'paid', 1729.05, 1420.97, 308.08, '2024-10-28', 0, 0, 'Wire', 'TX202410280001', 'On-time payment'),
    ('repay-uuid-020', 'loan-uuid-002', 10, '2024-11-28', 1729.05, 1427.99, 301.06, 'pending', 0, 0, 0, NULL, 0, 0, NULL, NULL, NULL),
    
    -- Loan 3 repayments (working capital)
    ('repay-uuid-021', 'loan-uuid-003', 1, '2024-02-30', 911.26, 817.42, 93.84, 'paid', 911.26, 817.42, 93.84, '2024-02-29', 0, 0, 'ACH', 'TX202402290001', 'On-time payment'),
    ('repay-uuid-022', 'loan-uuid-003', 2, '2024-03-30', 911.26, 822.53, 88.73, 'paid', 911.26, 822.53, 88.73, '2024-03-30', 0, 0, 'ACH', 'TX202403300001', 'On-time payment'),
    ('repay-uuid-023', 'loan-uuid-003', 3, '2024-04-30', 911.26, 827.68, 83.58, 'paid', 911.26, 827.68, 83.58, '2024-04-30', 0, 0, 'ACH', 'TX202404300001', 'On-time payment'),
    ('repay-uuid-024', 'loan-uuid-003', 4, '2024-05-30', 911.26, 832.86, 78.40, 'paid', 911.26, 832.86, 78.40, '2024-05-30', 0, 0, 'ACH', 'TX202405300001', 'On-time payment'),
    ('repay-uuid-025', 'loan-uuid-003', 5, '2024-06-30', 911.26, 838.09, 73.17, 'paid', 911.26, 838.09, 73.17, '2024-06-30', 0, 0, 'ACH', 'TX202406300001', 'On-time payment'),
    ('repay-uuid-026', 'loan-uuid-003', 6, '2024-07-30', 911.26, 843.36, 67.90, 'paid', 911.26, 843.36, 67.90, '2024-07-30', 0, 0, 'ACH', 'TX202407300001', 'On-time payment'),
    ('repay-uuid-027', 'loan-uuid-003', 7, '2024-08-30', 911.26, 848.66, 62.60, 'paid', 911.26, 848.66, 62.60, '2024-08-30', 0, 0, 'ACH', 'TX202408300001', 'On-time payment'),
    ('repay-uuid-028', 'loan-uuid-003', 8, '2024-09-30', 911.26, 854.01, 57.25, 'paid', 911.26, 854.01, 57.25, '2024-09-30', 0, 0, 'ACH', 'TX202409300001', 'On-time payment'),
    ('repay-uuid-029', 'loan-uuid-003', 9, '2024-10-30', 911.26, 859.40, 51.86, 'paid', 911.26, 859.40, 51.86, '2024-10-30', 0, 0, 'ACH', 'TX202410300001', 'On-time payment'),
    ('repay-uuid-030', 'loan-uuid-003', 10, '2024-11-30', 911.26, 864.83, 46.43, 'pending', 0, 0, 0, NULL, 0, 0, NULL, NULL, NULL)
ON CONFLICT (id) DO NOTHING;

-- Insert sample notifications
INSERT INTO notifications (
    id, user_id, title, message, notification_type, is_read, is_sent, 
    related_entity_type, related_entity_id, action_url
) VALUES
    ('notif-uuid-001', 'business-uuid-001', 'Loan Payment Due', 'Your loan payment of $1,485.12 is due on November 25, 2024', 'payment_due', false, true, 'loan', 'loan-uuid-001', '/loans/loan-uuid-001/pay'),
    ('notif-uuid-002', 'business-uuid-002', 'Payment Received', 'We have received your payment of $1,729.05 for loan LN2024010002', 'payment_received', true, true, 'loan', 'loan-uuid-002', '/loans/loan-uuid-002'),
    ('notif-uuid-003', 'individual-uuid-001', 'Loan Application Approved', 'Congratulations! Your loan application for $15,000 has been approved', 'loan_approved', true, true, 'loan', 'loan-uuid-003', '/loans/loan-uuid-003'),
    ('notif-uuid-004', 'business-uuid-003', 'Document Required', 'Please upload your latest financial statements to complete your loan application', 'document_required', false, true, 'loan', 'loan-uuid-004', '/loans/loan-uuid-004/documents'),
    ('notif-uuid-005', 'individual-uuid-002', 'Loan Application Rejected', 'Unfortunately, your loan application has been rejected due to credit score requirements', 'loan_rejected', true, true, 'loan', 'loan-uuid-005', '/loans/loan-uuid-005'),
    ('notif-uuid-006', 'business-uuid-001', 'Loan Disbursed', 'Your loan of $200,000 has been disbursed successfully', 'loan_disbursed', true, true, 'loan', 'loan-uuid-006', '/loans/loan-uuid-006'),
    ('notif-uuid-007', 'individual-uuid-003', 'Payment Due', 'Your credit line payment of $10,120.00 is due on November 16, 2024', 'payment_due', false, true, 'loan', 'loan-uuid-007', '/loans/loan-uuid-007/pay'),
    ('notif-uuid-008', 'business-uuid-002', 'Payment Received', 'We have received your payment of $1,729.05 for loan LN2024010002', 'payment_received', true, true, 'loan', 'loan-uuid-002', '/loans/loan-uuid-002'),
    ('notif-uuid-009', 'business-uuid-001', 'System Maintenance', 'Scheduled maintenance on November 30, 2024 from 2:00 AM to 4:00 AM EST', 'system_alert', false, true, NULL, NULL, '/maintenance'),
    ('notif-uuid-010', 'admin-uuid-001', 'New Loan Application', 'A new loan application requires review from business@acmecorp.com', 'loan_application', false, true, 'loan', 'loan-uuid-008', '/admin/loans/loan-uuid-008')
ON CONFLICT (id) DO NOTHING;

-- Insert sample audit logs
INSERT INTO audit_logs (
    id, user_id, action, entity_type, entity_id, old_values, new_values, ip_address, session_id, request_id
) VALUES
    ('audit-uuid-001', 'business-uuid-001', 'create', 'loan', 'loan-uuid-001', NULL, '{"status": "draft", "principal_amount": 50000}', '192.168.1.100', 'sess-001', 'req-001'),
    ('audit-uuid-002', 'business-uuid-001', 'submit', 'loan', 'loan-uuid-001', '{"status": "draft"}', '{"status": "pending"}', '192.168.1.100', 'sess-001', 'req-002'),
    ('audit-uuid-003', 'admin-uuid-001', 'approve', 'loan', 'loan-uuid-001', '{"status": "pending"}', '{"status": "approved", "interest_rate": 0.065}', '192.168.1.1', 'sess-admin-001', 'req-003'),
    ('audit-uuid-004', 'admin-uuid-001', 'disburse', 'loan', 'loan-uuid-001', '{"status": "approved"}', '{"status": "disbursed", "disbursement_date": "2024-01-25"}', '192.168.1.1', 'sess-admin-001', 'req-004'),
    ('audit-uuid-005', 'business-uuid-002', 'create', 'loan', 'loan-uuid-002', NULL, '{"status": "draft", "principal_amount": 75000}', '192.168.1.101', 'sess-002', 'req-005'),
    ('audit-uuid-006', 'admin-uuid-001', 'approve', 'loan', 'loan-uuid-002', '{"status": "pending"}', '{"status": "approved", "interest_rate": 0.058}', '192.168.1.1', 'sess-admin-001', 'req-006'),
    ('audit-uuid-007', 'admin-uuid-001', 'disburse', 'loan', 'loan-uuid-002', '{"status": "approved"}', '{"status": "disbursed", "disbursement_date": "2024-01-28"}', '192.168.1.1', 'sess-admin-001', 'req-007'),
    ('audit-uuid-008', 'individual-uuid-001', 'create', 'loan', 'loan-uuid-003', NULL, '{"status": "draft", "principal_amount": 15000}', '192.168.1.102', 'sess-003', 'req-008'),
    ('audit-uuid-009', 'admin-uuid-001', 'approve', 'loan', 'loan-uuid-003', '{"status": "pending"}', '{"status": "approved", "interest_rate": 0.075}', '192.168.1.1', 'sess-admin-001', 'req-009'),
    ('audit-uuid-010', 'admin-uuid-001', 'disburse', 'loan', 'loan-uuid-003', '{"status": "approved"}', '{"status": "disbursed", "disbursement_date": "2024-01-30"}', '192.168.1.1', 'sess-admin-001', 'req-010')
ON CONFLICT (id) DO NOTHING;

-- Update loan amounts and balances based on repayments
UPDATE loans SET amount_paid = 11082.72, remaining_balance = 42381.56 WHERE id = 'loan-uuid-001';
UPDATE loans SET amount_paid = 13807.14, remaining_balance = 69187.42 WHERE id = 'loan-uuid-002';
UPDATE loans SET amount_paid = 6622.34, remaining_balance = 9780.35 WHERE id = 'loan-uuid-003';
UPDATE loans SET amount_paid = 24768.46, remaining_balance = 175264.18 WHERE id = 'loan-uuid-006';
UPDATE loans SET amount_paid = 3330.66, remaining_balance = 6789.34 WHERE id = 'loan-uuid-007';
UPDATE loans SET amount_paid = 10499.77, remaining_balance = 38715.29 WHERE id = 'loan-uuid-008';

-- Insert sample documents
INSERT INTO documents (
    id, user_id, loan_id, name, file_path, file_size, mime_type, document_type, 
    description, is_verified, verified_by, verification_notes, version
) VALUES
    ('doc-uuid-001', 'business-uuid-001', 'loan-uuid-001', 'Business License.pdf', '/uploads/documents/business-license-acme.pdf', 1024000, 'application/pdf', 'business_license', 'ACME Corporation business license', true, 'admin-uuid-001', 'Valid business license', 1),
    ('doc-uuid-002', 'business-uuid-001', 'loan-uuid-001', 'Financial Statements 2023.xlsx', '/uploads/documents/financial-statements-acme-2023.xlsx', 2048000, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'financial_statement', 'Annual financial statements for 2023', true, 'admin-uuid-001', 'Reviewed and verified', 1),
    ('doc-uuid-003', 'business-uuid-001', NULL, 'Tax Return 2023.pdf', '/uploads/documents/tax-return-acme-2023.pdf', 1536000, 'application/pdf', 'tax_return', 'Business tax return for 2023', true, 'admin-uuid-001', 'Accepted', 1),
    ('doc-uuid-004', 'business-uuid-002', 'loan-uuid-002', 'Equipment Invoice.pdf', '/uploads/documents/equipment-invoice-techstartup.pdf', 512000, 'application/pdf', 'collateral_document', 'Invoice for equipment being financed', true, 'admin-uuid-001', 'Verified equipment value', 1),
    ('doc-uuid-005', 'business-uuid-002', NULL, 'Bank Statement.pdf', '/uploads/documents/bank-statement-techstartup.pdf', 768000, 'application/pdf', 'bank_statement', 'Recent bank statement', true, 'admin-uuid-001', 'Account verified', 1),
    ('doc-uuid-006', 'individual-uuid-001', 'loan-uuid-003', 'Pay Stubs.pdf', '/uploads/documents/paystubs-johndoe.pdf', 256000, 'application/pdf', 'income_proof', 'Recent pay stubs', true, 'admin-uuid-001', 'Income verified', 1),
    ('doc-uuid-007', 'business-uuid-003', 'loan-uuid-004', 'Business Plan.pdf', '/uploads/documents/business-plan-bistro.pdf', 3072000, 'application/pdf', 'other', 'Restaurant business plan', false, NULL, NULL, 1),
    ('doc-uuid-008', 'individual-uuid-003', 'loan-uuid-007', 'Identity Document.pdf', '/uploads/documents/identity-mikebrown.pdf', 512000, 'application/pdf', 'identity', 'Driver license', true, 'admin-uuid-001', 'Identity verified', 1)
ON CONFLICT (id) DO NOTHING;

-- Note: Password hashes above are all for "password123" for demo purposes
-- In a real system, these would be properly generated using:
-- import bcrypt
-- bcrypt.hashpw("password123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

-- Create a function to update next payment dates
CREATE OR REPLACE FUNCTION update_next_payment_dates()
RETURNS void AS $$
BEGIN
    -- Update next payment dates based on repayment schedule
    UPDATE loans SET next_payment_date = (
        SELECT due_date 
        FROM repayments 
        WHERE loan_id = loans.id 
        AND status = 'pending' 
        ORDER BY payment_number 
        LIMIT 1
    );
END;
$$ LANGUAGE plpgsql;

-- Execute the function to update next payment dates
SELECT update_next_payment_dates();