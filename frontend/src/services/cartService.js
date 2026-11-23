import api from './api';

export const cartService = {
  // Cart Endpoints
  async getCart() {
    const res = await api.get('/api/cart');
    return res.data;
  },

  async addToCart(productId, quantity = 1) {
    const res = await api.post('/api/cart/items', {
      product_id: productId,
      quantity,
    });
    return res.data;
  },

  async updateQuantity(productId, quantity) {
    const res = await api.put(`/api/cart/items/${productId}`, {
      quantity,
    });
    return res.data;
  },

  async removeFromCart(productId) {
    const res = await api.delete(`/api/cart/items/${productId}`);
    return res.data;
  },

  async clearCart() {
    const res = await api.delete('/api/cart');
    return res.data;
  },

  // Wishlist Endpoints
  async getWishlist() {
    const res = await api.get('/api/wishlist');
    return res.data;
  },

  async addToWishlist(productId) {
    const res = await api.post(`/api/wishlist/items/${productId}`);
    return res.data;
  },

  async removeFromWishlist(productId) {
    const res = await api.delete(`/api/wishlist/items/${productId}`);
    return res.data;
  },

  async moveToCart(productId) {
    const res = await api.post(`/api/wishlist/items/${productId}/move-to-cart`);
    return res.data;
  },
};
