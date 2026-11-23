import api from './api';

export const authService = {
  async register(customerData) {
    const res = await api.post('/api/auth/register', customerData);
    return res.data;
  },

  async registerSeller(sellerData) {
    const res = await api.post('/api/auth/register-seller', sellerData);
    return res.data;
  },

  async login(credentials) {
    const res = await api.post('/api/auth/login', credentials);
    return res.data;
  },

  async logout() {
    try {
      await api.post('/api/auth/logout');
    } catch (e) {
      // Ignore network errors on logout
    } finally {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      localStorage.removeItem('user');
    }
  },

  async getProfile() {
    const res = await api.get('/api/users/profile');
    return res.data;
  },

  async updateProfile(profileData) {
    const res = await api.put('/api/users/profile', profileData);
    return res.data;
  },

  // Admin APIs
  async getSellers(status = null, page = 1) {
    const params = { page };
    if (status) params.status = status;
    const res = await api.get('/api/users/sellers', { params });
    return res.data;
  },

  async updateSellerStatus(sellerId, status, adminNotes = '') {
    const res = await api.put(`/api/users/sellers/${sellerId}/status`, {
      status,
      admin_notes: adminNotes,
    });
    return res.data;
  },

  async getUserStats() {
    const res = await api.get('/api/users/stats');
    return res.data;
  },

  async getCustomers(page = 1, limit = 20) {
    const res = await api.get('/api/users/customers', { params: { page, limit } });
    return res.data;
  },
};
