import api from './api';

export const productService = {
  // Public Products
  async getProducts(params = {}) {
    const res = await api.get('/api/products', { params });
    return res.data;
  },

  async getProductById(id) {
    const res = await api.get(`/api/products/${id}`);
    return res.data;
  },

  // Categories
  async getCategories() {
    const res = await api.get('/api/categories');
    return res.data;
  },

  async createCategory(categoryData) {
    const res = await api.post('/api/categories', categoryData);
    return res.data;
  },

  async updateCategory(id, categoryData) {
    const res = await api.put(`/api/categories/${id}`, categoryData);
    return res.data;
  },

  async deleteCategory(id) {
    const res = await api.delete(`/api/categories/${id}`);
    return res.data;
  },

  // Seller Dashboard Products
  async getSellerProducts(page = 1, limit = 20) {
    const res = await api.get('/api/products/seller/my-products', { params: { page, limit } });
    return res.data;
  },

  async getSellerStats() {
    const res = await api.get('/api/products/seller/stats');
    return res.data;
  },

  async getAdminCatalogStats() {
    const res = await api.get('/api/products/admin/stats');
    return res.data;
  },

  async createProduct(productData) {
    const res = await api.post('/api/products', productData);
    return res.data;
  },

  async updateProduct(id, productData) {
    const res = await api.put(`/api/products/${id}`, productData);
    return res.data;
  },

  async deleteProduct(id) {
    const res = await api.delete(`/api/products/${id}`);
    return res.data;
  },

  // Reviews
  async getReviews(productId) {
    const res = await api.get(`/api/products/${productId}/reviews`);
    return res.data;
  },

  async submitReview(productId, reviewData) {
    const res = await api.post(`/api/products/${productId}/reviews`, reviewData);
    return res.data;
  },
};
