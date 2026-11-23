import api from './api';

export const aiService = {
  // Send natural language message to AI Shopping Assistant
  async chat(message, conversationId = null, userId = null, context = null) {
    const res = await api.post('/api/ai/chat', {
      message,
      conversation_id: conversationId,
      user_id: userId,
      context,
    });
    return res.data;
  },

  // Get content-based or trending recommendations
  async getRecommendations(productId = null, limit = 4) {
    const params = { limit };
    if (productId) params.product_id = productId;
    const res = await api.get('/api/ai/recommendations', { params });
    return res.data;
  },

  // Get user personalized recommendations
  async getUserRecommendations(userId, limit = 4) {
    const res = await api.get('/api/ai/recommendations/for-user', {
      params: { user_id: userId, limit },
    });
    return res.data;
  },

  // Get trending products
  async getTrending(limit = 6) {
    const res = await api.get('/api/ai/recommendations/trending', {
      params: { limit },
    });
    return res.data;
  },
};
