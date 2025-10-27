import axios from 'axios';
import type {
  User,
  LoginCredentials,
  Loan,
  LoanProduct,
  Repayment,
  Document,
  Notification,
  DashboardStats,
  ApiResponse,
  PaginatedResponse
} from '../types';

// Create axios instance with base configuration
const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle common errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Authentication API
export const authApi = {
  login: (credentials: LoginCredentials): Promise<ApiResponse<{ access_token: string; user: User }>> =>
    api.post('/auth/login', credentials).then(res => res.data),

  register: (userData: Partial<User> & { password: string }): Promise<ApiResponse<{ access_token: string; user: User }>> =>
    api.post('/auth/register', userData).then(res => res.data),

  logout: (): Promise<ApiResponse> =>
    api.post('/auth/logout').then(res => res.data),

  getProfile: (): Promise<ApiResponse<User>> =>
    api.get('/auth/me').then(res => res.data),

  refreshToken: (): Promise<ApiResponse<{ access_token: string }>> =>
    api.post('/auth/refresh').then(res => res.data),

  changePassword: (oldPassword: string, newPassword: string): Promise<ApiResponse> =>
    api.post('/auth/change-password', { old_password: oldPassword, new_password: newPassword }).then(res => res.data),
};

// Loans API
export const loansApi = {
  getLoans: (params?: { status?: string; page?: number; limit?: number }): Promise<ApiResponse<PaginatedResponse<Loan>>> =>
    api.get('/loans', { params }).then(res => res.data),

  getLoan: (id: string): Promise<ApiResponse<Loan>> =>
    api.get(`/loans/${id}`).then(res => res.data),

  createLoan: (loanData: Partial<Loan>): Promise<ApiResponse<Loan>> =>
    api.post('/loans', loanData).then(res => res.data),

  updateLoan: (id: string, loanData: Partial<Loan>): Promise<ApiResponse<Loan>> =>
    api.put(`/loans/${id}`, loanData).then(res => res.data),

  deleteLoan: (id: string): Promise<ApiResponse> =>
    api.delete(`/loans/${id}`).then(res => res.data),

  approveLoan: (id: string): Promise<ApiResponse<Loan>> =>
    api.post(`/loans/${id}/approve`).then(res => res.data),

  rejectLoan: (id: string, reason: string): Promise<ApiResponse<Loan>> =>
    api.post(`/loans/${id}/reject`, { reason }).then(res => res.data),

  disburseLoan: (id: string): Promise<ApiResponse<Loan>> =>
    api.post(`/loans/${id}/disburse`).then(res => res.data),

  getLoanRepayments: (loanId: string): Promise<ApiResponse<Repayment[]>> =>
    api.get(`/loans/${loanId}/repayments`).then(res => res.data),
};

// Loan Products API
export const loanProductsApi = {
  getLoanProducts: (): Promise<ApiResponse<LoanProduct[]>> =>
    api.get('/loan-products').then(res => res.data),

  getLoanProduct: (id: string): Promise<ApiResponse<LoanProduct>> =>
    api.get(`/loan-products/${id}`).then(res => res.data),

  createLoanProduct: (productData: Partial<LoanProduct>): Promise<ApiResponse<LoanProduct>> =>
    api.post('/loan-products', productData).then(res => res.data),

  updateLoanProduct: (id: string, productData: Partial<LoanProduct>): Promise<ApiResponse<LoanProduct>> =>
    api.put(`/loan-products/${id}`, productData).then(res => res.data),

  deleteLoanProduct: (id: string): Promise<ApiResponse> =>
    api.delete(`/loan-products/${id}`).then(res => res.data),

  checkEligibility: (productId: string, amount: number): Promise<ApiResponse<{ eligible: boolean; message: string }>> =>
    api.get(`/loan-products/${productId}/eligibility`, { params: { amount } }).then(res => res.data),
};

// Documents API
export const documentsApi = {
  getDocuments: (loanId?: string): Promise<ApiResponse<Document[]>> =>
    api.get('/documents', { params: { loan_id: loanId } }).then(res => res.data),

  uploadDocument: (file: File, type: string, loanId?: string): Promise<ApiResponse<Document>> => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('type', type);
    if (loanId) formData.append('loan_id', loanId);

    return api.post('/documents/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }).then(res => res.data);
  },

  downloadDocument: (id: string): Promise<Blob> =>
    api.get(`/documents/${id}/download`, { responseType: 'blob' }).then(res => res.data),

  deleteDocument: (id: string): Promise<ApiResponse> =>
    api.delete(`/documents/${id}`).then(res => res.data),

  verifyDocument: (id: string): Promise<ApiResponse<Document>> =>
    api.post(`/documents/${id}/verify`).then(res => res.data),
};

// Notifications API
export const notificationsApi = {
  getNotifications: (): Promise<ApiResponse<Notification[]>> =>
    api.get('/notifications').then(res => res.data),

  markAsRead: (id: string): Promise<ApiResponse> =>
    api.put(`/notifications/${id}/read`).then(res => res.data),

  markAllAsRead: (): Promise<ApiResponse> =>
    api.put('/notifications/read-all').then(res => res.data),

  deleteNotification: (id: string): Promise<ApiResponse> =>
    api.delete(`/notifications/${id}`).then(res => res.data),
};

// Dashboard API
export const dashboardApi = {
  getAdminStats: (): Promise<ApiResponse<DashboardStats>> =>
    api.get('/dashboard/admin').then(res => res.data),

  getClientStats: (): Promise<ApiResponse<DashboardStats>> =>
    api.get('/dashboard/client').then(res => res.data),

  getLoansAnalytics: (params?: { period?: string }): Promise<ApiResponse<any>> =>
    api.get('/dashboard/analytics', { params }).then(res => res.data),
};

// Users API (Admin only)
export const usersApi = {
  getUsers: (params?: { role?: string; page?: number; limit?: number }): Promise<ApiResponse<PaginatedResponse<User>>> =>
    api.get('/users', { params }).then(res => res.data),

  getUser: (id: string): Promise<ApiResponse<User>> =>
    api.get(`/users/${id}`).then(res => res.data),

  updateUser: (id: string, userData: Partial<User>): Promise<ApiResponse<User>> =>
    api.put(`/users/${id}`, userData).then(res => res.data),

  deleteUser: (id: string): Promise<ApiResponse> =>
    api.delete(`/users/${id}`).then(res => res.data),
};

export default api;