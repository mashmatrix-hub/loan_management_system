// TypeScript type definitions for the Loan Management System

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: 'admin' | 'business' | 'individual';
  created_at: string;
  updated_at: string;
}

export interface LoginCredentials {
  email: string;
  password: string;
  role: 'admin' | 'business' | 'individual';
}

export interface LoanProduct {
  id: string;
  name: string;
  description: string;
  min_amount: number;
  max_amount: number;
  min_term_months: number;
  max_term_months: number;
  interest_rate_min: number;
  interest_rate_max: number;
  type: 'personal' | 'business' | 'mortgage' | 'auto' | 'other';
  requirements: string[];
  features: string[];
  is_active: boolean;
  created_at: string;
}

export interface Loan {
  id: string;
  user_id: string;
  loan_product_id: string;
  loan_product?: LoanProduct;
  amount: number;
  term_months: number;
  interest_rate: number;
  monthly_payment: number;
  total_amount: number;
  status: 'draft' | 'pending' | 'approved' | 'rejected' | 'disbursed' | 'active' | 'completed' | 'defaulted';
  purpose: string;
  business_info?: any;
  collateral_info?: any;
  created_at: string;
  updated_at: string;
  disbursement_date?: string;
  due_date: string;
  approved_by?: string;
  approved_at?: string;
  rejected_reason?: string;
}

export interface Repayment {
  id: string;
  loan_id: string;
  amount: number;
  due_date: string;
  paid_amount: number;
  paid_date?: string;
  status: 'pending' | 'paid' | 'overdue' | 'partial';
  payment_method?: string;
  transaction_id?: string;
  created_at: string;
}

export interface Document {
  id: string;
  loan_id?: string;
  user_id: string;
  filename: string;
  original_name: string;
  mime_type: string;
  size: number;
  type: 'identity' | 'income' | 'collateral' | 'business' | 'other';
  uploaded_at: string;
  verified: boolean;
  verified_at?: string;
  verified_by?: string;
}

export interface Notification {
  id: string;
  user_id: string;
  title: string;
  message: string;
  type: 'info' | 'success' | 'warning' | 'error';
  is_read: boolean;
  created_at: string;
}

export interface DashboardStats {
  totalLoans: number;
  pendingApprovals: number;
  disbursedAmount: number;
  activeLoans: number;
  overdueAmount: number;
  monthlyDisbursement: { month: string; amount: number }[];
  loanStatusDistribution: { status: string; count: number }[];
}

// API Response types
export interface ApiResponse<T = any> {
  success: boolean;
  data?: T;
  message?: string;
  errors?: string[];
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  per_page: number;
  pages: number;
}