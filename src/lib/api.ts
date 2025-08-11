import axios from 'axios';

// Create axios instance with default config
const api = axios.create({
  baseURL: 'http://localhost:5000/api',
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (email: string, password: string) =>
    api.post('/auth/login', { email, password }),

  register: (email: string, password: string, full_name: string) =>
    api.post('/auth/register', { email, password, full_name }),

  logout: () => api.post('/auth/logout'),

  getCurrentUser: () => api.get('/auth/me'),

  checkSession: () => api.get('/auth/check-session'),
};

// Employee API
export const employeeAPI = {
  getProfile: () => api.get('/employee/profile'),

  updateProfile: (profileData: any) =>
    api.put('/employee/profile', profileData),

  getDashboard: () => api.get('/employee/dashboard'),
};

// Admin API
export const adminAPI = {
  getDashboard: () => api.get('/admin/dashboard'),

  getAllEmployees: () => api.get('/admin/employees'),

  updateEmployee: (employeeId: number, data: any) =>
    api.put(`/admin/employees/${employeeId}`, data),

  deleteEmployee: (employeeId: number) =>
    api.delete(`/admin/employees/${employeeId}`),

  getPayrollData: () => api.get('/admin/payroll'),
};

// Leave API
export const leaveAPI = {
  createRequest: (leaveData: any) => api.post('/leave/request', leaveData),

  getMyRequests: () => api.get('/leave/my-requests'),

  getAllRequests: (status?: string) => {
    const params = status ? { status } : {};
    return api.get('/leave/all', { params });
  },

  approveRequest: (leaveId: number, action: 'approve' | 'reject', adminNotes?: string) =>
    api.put(`/leave/${leaveId}/approve`, { action, admin_notes: adminNotes }),

  deleteRequest: (leaveId: number) => api.delete(`/leave/${leaveId}`),
};

// Invoice API
export const invoiceAPI = {
  create: (invoiceData: any) => api.post('/invoice/', invoiceData),

  getAll: (search?: string) => {
    const params = search ? { search } : {};
    return api.get('/invoice/', { params });
  },

  getDetail: (invoiceId: number) => api.get(`/invoice/${invoiceId}`),

  update: (invoiceId: number, data: any) => api.put(`/invoice/${invoiceId}`, data),

  delete: (invoiceId: number) => api.delete(`/invoice/${invoiceId}`),
};

// Quotation API
export const quotationAPI = {
  create: (quotationData: any) => api.post('/quotation/', quotationData),

  getAll: (search?: string, status?: string) => {
    const params: any = {};
    if (search) params.search = search;
    if (status) params.status = status;
    return api.get('/quotation/', { params });
  },

  getDetail: (quotationId: number) => api.get(`/quotation/${quotationId}`),

  update: (quotationId: number, data: any) => api.put(`/quotation/${quotationId}`, data),

  delete: (quotationId: number) => api.delete(`/quotation/${quotationId}`),

  calculateTotals: (items: any[], payePercentage: number) =>
    api.post('/quotation/calculate-totals', { items, paye_percentage: payePercentage }),
};

export default api;
