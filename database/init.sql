-- Enterprise Loan Management System Database Initialization Script

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create custom types/enums
DO $$
BEGIN
    -- User roles
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'user_role') THEN
        CREATE TYPE user_role AS ENUM ('admin', 'business', 'individual');
    END IF;
    
    -- Loan statuses
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'loan_status') THEN
        CREATE TYPE loan_status AS ENUM ('draft', 'pending', 'under_review', 'approved', 'rejected', 'disbursed', 'active', 'completed', 'defaulted', 'closed');
    END IF;
    
    -- Loan types
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'loan_type') THEN
        CREATE TYPE loan_type AS ENUM ('business', 'equipment', 'real_estate', 'working_capital', 'startup', 'bridge');
    END IF;
    
    -- Loan product statuses
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'loan_product_status') THEN
        CREATE TYPE loan_product_status AS ENUM ('active', 'inactive', 'archived');
    END IF;
    
    -- Payment statuses
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'payment_status') THEN
        CREATE TYPE payment_status AS ENUM ('pending', 'paid', 'late', 'partial', 'overdue');
    END IF;
    
    -- Document types
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'document_type') THEN
        CREATE TYPE document_type AS ENUM ('identity', 'income_proof', 'business_license', 'financial_statement', 'collateral_document', 'insurance', 'tax_return', 'bank_statement', 'other');
    END IF;
    
    -- Notification types
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'notification_type') THEN
        CREATE TYPE notification_type AS ENUM ('loan_application', 'loan_approved', 'loan_rejected', 'payment_due', 'payment_received', 'loan_disbursed', 'document_required', 'system_alert', 'general');
    END IF;
    
    -- Action types for audit logs
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'action_type') THEN
        CREATE TYPE action_type AS ENUM ('create', 'update', 'delete', 'login', 'logout', 'approve', 'reject', 'disburse', 'payment', 'document_upload', 'document_verify');
    END IF;
END $$;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id VARCHAR PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    email VARCHAR UNIQUE NOT NULL,
    password_hash VARCHAR NOT NULL,
    first_name VARCHAR NOT NULL,
    last_name VARCHAR NOT NULL,
    phone VARCHAR,
    role user_role NOT NULL DEFAULT 'individual',
    is_active BOOLEAN DEFAULT true,
    is_verified BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    last_login TIMESTAMPTZ,
    
    -- Business specific fields
    company_name VARCHAR,
    business_type VARCHAR,
    registration_number VARCHAR,
    tax_id VARCHAR,
    
    -- Profile fields
    address TEXT,
    city VARCHAR,
    state VARCHAR,
    zip_code VARCHAR,
    country VARCHAR DEFAULT 'US',
    date_of_birth TIMESTAMPTZ
);

-- Loan products table
CREATE TABLE IF NOT EXISTS loan_products (
    id VARCHAR PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    name VARCHAR NOT NULL,
    description TEXT,
    loan_type loan_type NOT NULL,
    
    -- Loan terms
    min_amount DECIMAL(12,2) NOT NULL,
    max_amount DECIMAL(12,2) NOT NULL,
    min_term_months INTEGER NOT NULL,
    max_term_months INTEGER NOT NULL,
    
    -- Interest and fees
    base_interest_rate DECIMAL(5,4) NOT NULL,
    processing_fee_percentage DECIMAL(5,4) DEFAULT 0,
    processing_fee_flat DECIMAL(8,2) DEFAULT 0,
    
    -- Eligibility criteria
    min_credit_score INTEGER DEFAULT 600,
    max_debt_to_income_ratio DECIMAL(5,4),
    min_business_age_months INTEGER DEFAULT 12,
    min_annual_revenue DECIMAL(12,2),
    
    -- Collateral requirements
    requires_collateral BOOLEAN DEFAULT false,
    min_collateral_coverage DECIMAL(5,4),
    
    -- Features
    allows_prepayment BOOLEAN DEFAULT true,
    prepayment_penalty DECIMAL(5,4) DEFAULT 0,
    supports_co_lending BOOLEAN DEFAULT false,
    
    -- Status and metadata
    status loan_product_status DEFAULT 'active',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by VARCHAR,
    
    CONSTRAINT valid_amounts CHECK (min_amount > 0 AND max_amount > min_amount),
    CONSTRAINT valid_terms CHECK (min_term_months > 0 AND max_term_months >= min_term_months),
    CONSTRAINT valid_rate CHECK (base_interest_rate > 0 AND base_interest_rate < 1),
    CONSTRAINT valid_credit_score CHECK (min_credit_score >= 300 AND min_credit_score <= 850)
);

-- Loans table
CREATE TABLE IF NOT EXISTS loans (
    id VARCHAR PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    user_id VARCHAR NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    loan_product_id VARCHAR NOT NULL REFERENCES loan_products(id),
    
    -- Loan details
    loan_number VARCHAR UNIQUE NOT NULL,
    principal_amount DECIMAL(12,2) NOT NULL,
    interest_rate DECIMAL(5,4) NOT NULL,
    loan_term_months INTEGER NOT NULL,
    loan_type loan_type NOT NULL,
    status loan_status DEFAULT 'draft',
    
    -- Dates
    application_date TIMESTAMPTZ DEFAULT NOW(),
    approval_date TIMESTAMPTZ,
    disbursement_date TIMESTAMPTZ,
    maturity_date TIMESTAMPTZ,
    next_payment_date TIMESTAMPTZ,
    
    -- Financial calculations
    total_interest DECIMAL(12,2) DEFAULT 0,
    total_amount DECIMAL(12,2) DEFAULT 0,
    monthly_payment DECIMAL(10,2) DEFAULT 0,
    remaining_balance DECIMAL(12,2) DEFAULT 0,
    amount_paid DECIMAL(12,2) DEFAULT 0,
    
    -- Risk and compliance
    credit_score INTEGER,
    risk_rating DECIMAL(3,2),
    collateral_value DECIMAL(12,2),
    
    -- Admin fields
    approved_by VARCHAR,
    rejection_reason TEXT,
    notes TEXT,
    
    -- Co-lending fields
    lead_lender_percentage DECIMAL(5,2) DEFAULT 100.00,
    co_lenders JSONB,
    
    CONSTRAINT valid_principal CHECK (principal_amount > 0),
    CONSTRAINT valid_rate CHECK (interest_rate >= 0 AND interest_rate < 1),
    CONSTRAINT valid_term CHECK (loan_term_months > 0 AND loan_term_months <= 600),
    CONSTRAINT valid_credit_score CHECK (credit_score IS NULL OR (credit_score >= 300 AND credit_score <= 850)),
    CONSTRAINT valid_risk CHECK (risk_rating IS NULL OR (risk_rating >= 0 AND risk_rating <= 1)),
    CONSTRAINT valid_lender_percentage CHECK (lead_lender_percentage > 0 AND lead_lender_percentage <= 100)
);

-- Repayments table
CREATE TABLE IF NOT EXISTS repayments (
    id VARCHAR PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    loan_id VARCHAR NOT NULL REFERENCES loans(id) ON DELETE CASCADE,
    
    -- Payment details
    payment_number INTEGER NOT NULL,
    due_date TIMESTAMPTZ NOT NULL,
    due_amount DECIMAL(10,2) NOT NULL,
    principal_amount DECIMAL(10,2) NOT NULL,
    interest_amount DECIMAL(10,2) NOT NULL,
    fees_amount DECIMAL(8,2) DEFAULT 0,
    
    -- Payment status
    status payment_status DEFAULT 'pending',
    paid_amount DECIMAL(10,2) DEFAULT 0,
    principal_paid DECIMAL(10,2) DEFAULT 0,
    interest_paid DECIMAL(10,2) DEFAULT 0,
    fees_paid DECIMAL(8,2) DEFAULT 0,
    
    -- Payment dates
    paid_date TIMESTAMPTZ,
    late_fee DECIMAL(8,2) DEFAULT 0,
    late_fee_paid DECIMAL(8,2) DEFAULT 0,
    
    -- Notes
    payment_method VARCHAR,
    transaction_id VARCHAR,
    notes TEXT,
    
    CONSTRAINT valid_payment_number CHECK (payment_number > 0),
    CONSTRAINT valid_amounts CHECK (due_amount >= 0 AND principal_amount >= 0 AND interest_amount >= 0 AND fees_amount >= 0)
);

-- Documents table
CREATE TABLE IF NOT EXISTS documents (
    id VARCHAR PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    user_id VARCHAR REFERENCES users(id) ON DELETE CASCADE,
    loan_id VARCHAR REFERENCES loans(id) ON DELETE CASCADE,
    
    -- Document details
    name VARCHAR NOT NULL,
    file_path VARCHAR NOT NULL,
    file_size INTEGER,
    mime_type VARCHAR,
    document_type document_type NOT NULL,
    
    -- Metadata
    description TEXT,
    tags JSONB,
    is_verified BOOLEAN DEFAULT false,
    verified_by VARCHAR,
    verified_at TIMESTAMPTZ,
    verification_notes TEXT,
    
    -- Versioning
    version INTEGER DEFAULT 1,
    parent_document_id VARCHAR REFERENCES documents(id),
    
    -- Dates
    uploaded_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    
    CONSTRAINT valid_version CHECK (version > 0),
    CONSTRAINT valid_file_size CHECK (file_size IS NULL OR file_size >= 0)
);

-- Notifications table
CREATE TABLE IF NOT EXISTS notifications (
    id VARCHAR PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    user_id VARCHAR NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    -- Notification content
    title VARCHAR NOT NULL,
    message TEXT NOT NULL,
    notification_type notification_type NOT NULL,
    
    -- Status
    is_read BOOLEAN DEFAULT false,
    is_sent BOOLEAN DEFAULT false,
    read_at TIMESTAMPTZ,
    sent_at TIMESTAMPTZ,
    
    -- Additional data
    related_entity_type VARCHAR,
    related_entity_id VARCHAR,
    action_url VARCHAR,
    
    -- Dates
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Audit logs table
CREATE TABLE IF NOT EXISTS audit_logs (
    id VARCHAR PRIMARY KEY DEFAULT uuid_generate_v4()::text,
    user_id VARCHAR REFERENCES users(id) ON DELETE SET NULL,
    
    -- Action details
    action action_type NOT NULL,
    entity_type VARCHAR NOT NULL,
    entity_id VARCHAR,
    
    -- Changes
    old_values JSONB,
    new_values JSONB,
    
    -- Metadata
    ip_address VARCHAR,
    user_agent TEXT,
    request_id VARCHAR,
    session_id VARCHAR,
    
    -- Timestamp
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- System settings table
CREATE TABLE IF NOT EXISTS system_settings (
    key VARCHAR PRIMARY KEY,
    value JSONB,
    description TEXT,
    data_type VARCHAR DEFAULT 'string',
    is_encrypted BOOLEAN DEFAULT false,
    updated_by VARCHAR REFERENCES users(id),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);
CREATE INDEX IF NOT EXISTS idx_users_active ON users(is_active);

CREATE INDEX IF NOT EXISTS idx_loans_user_id ON loans(user_id);
CREATE INDEX IF NOT EXISTS idx_loans_product_id ON loans(loan_product_id);
CREATE INDEX IF NOT EXISTS idx_loans_status ON loans(status);
CREATE INDEX IF NOT EXISTS idx_loans_number ON loans(loan_number);
CREATE INDEX IF NOT EXISTS idx_loans_application_date ON loans(application_date);

CREATE INDEX IF NOT EXISTS idx_repayments_loan_id ON repayments(loan_id);
CREATE INDEX IF NOT EXISTS idx_repayments_status ON repayments(status);
CREATE INDEX IF NOT EXISTS idx_repayments_due_date ON repayments(due_date);

CREATE INDEX IF NOT EXISTS idx_documents_user_id ON documents(user_id);
CREATE INDEX IF NOT EXISTS idx_documents_loan_id ON documents(loan_id);
CREATE INDEX IF NOT EXISTS idx_documents_type ON documents(document_type);

CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON notifications(user_id);
CREATE INDEX IF NOT EXISTS idx_notifications_read ON notifications(is_read);
CREATE INDEX IF NOT EXISTS idx_notifications_type ON notifications(notification_type);

CREATE INDEX IF NOT EXISTS idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_action ON audit_logs(action);
CREATE INDEX IF NOT EXISTS idx_audit_logs_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at);

CREATE INDEX IF NOT EXISTS idx_loan_products_type ON loan_products(loan_type);
CREATE INDEX IF NOT EXISTS idx_loan_products_status ON loan_products(status);

-- Create functions for updated_at trigger
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_loan_products_updated_at BEFORE UPDATE ON loan_products FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_documents_updated_at BEFORE UPDATE ON documents FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_system_settings_updated_at BEFORE UPDATE ON system_settings FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert default system settings
INSERT INTO system_settings (key, value, description, data_type) VALUES
('company_name', '"Enterprise Loan Management System"', 'Company name for the system', 'string'),
('company_email', '"info@loanmanagementsystem.com"', 'Company contact email', 'string'),
('company_phone', '"+1-800-LOAN-MGT"', 'Company contact phone', 'string'),
('default_interest_rate', '0.055', 'Default interest rate (5.5%)', 'number'),
('min_loan_amount', '1000.00', 'Minimum loan amount', 'number'),
('max_loan_amount', '1000000.00', 'Maximum loan amount', 'number'),
('processing_fee_percentage', '0.02', 'Default processing fee percentage', 'number'),
('late_fee_percentage', '0.05', 'Late fee percentage', 'number'),
('late_fee_flat', '25.00', 'Flat late fee amount', 'number'),
('system_maintenance_mode', 'false', 'System maintenance mode', 'boolean')
ON CONFLICT (key) DO NOTHING;

-- Grant permissions (adjust as needed for your deployment)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO loan_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO loan_user;
-- GRANT ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA public TO loan_user;