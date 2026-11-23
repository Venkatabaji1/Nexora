import api from './api';

export const orderService = {
  // Checkout & Customer Orders
  async checkout(shippingAddress, paymentMethod = 'Cash on Delivery') {
    const res = await api.post('/api/orders/checkout', {
      shipping_address: shippingAddress,
      payment_method: paymentMethod,
    });
    return res.data;
  },

  async getMyOrders(page = 1, limit = 20) {
    const res = await api.get('/api/orders/my-orders', { params: { page, limit } });
    return res.data;
  },

  async getOrderById(orderId) {
    const res = await api.get(`/api/orders/${orderId}`);
    return res.data;
  },

  async cancelOrder(orderId, reason = '') {
    const res = await api.post(`/api/orders/${orderId}/cancel`, { reason });
    return res.data;
  },

  // Seller Dashboard Orders
  async getSellerOrders(page = 1, limit = 20) {
    const res = await api.get('/api/orders/seller/my-orders', { params: { page, limit } });
    return res.data;
  },

  async getSellerStats() {
    const res = await api.get('/api/orders/seller/stats');
    return res.data;
  },

  // Admin Portal Orders
  async getAdminOrders(status = null, page = 1, limit = 20) {
    const params = { page, limit };
    if (status) params.status = status;
    const res = await api.get('/api/orders/admin/all', { params });
    return res.data;
  },

  async getAdminStats() {
    const res = await api.get('/api/orders/admin/stats');
    return res.data;
  },

  async updateOrderStatus(orderId, status, note = '') {
    const res = await api.put(`/api/orders/${orderId}/status`, { status, note });
    return res.data;
  },
};
