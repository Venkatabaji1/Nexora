import React, { createContext, useContext, useState, useEffect } from 'react';
import { cartService } from '../services/cartService';
import { useAuth } from './AuthContext';

const CartContext = createContext(null);

export const CartProvider = ({ children }) => {
  const { isAuthenticated } = useAuth();
  const [cart, setCart] = useState({
    items: [],
    subtotal: 0,
    discount_total: 0,
    shipping_fee: 0,
    final_total: 0,
    item_count: 0,
  });
  const [loading, setLoading] = useState(false);

  const fetchCart = async () => {
    if (!isAuthenticated) {
      setCart({
        items: [],
        subtotal: 0,
        discount_total: 0,
        shipping_fee: 0,
        final_total: 0,
        item_count: 0,
      });
      return;
    }

    try {
      setLoading(true);
      const data = await cartService.getCart();
      if (data) {
        setCart(data);
      }
    } catch (err) {
      console.error('Failed to load cart:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCart();
  }, [isAuthenticated]);

  const addToCart = async (product, quantity = 1) => {
    if (!isAuthenticated) {
      window.location.href = `/login?redirect=${encodeURIComponent(window.location.pathname)}`;
      return;
    }
    const productId = typeof product === 'object' ? product.id : product;
    const updated = await cartService.addToCart(productId, quantity);
    setCart(updated);
    return updated;
  };

  const updateQuantity = async (productId, quantity) => {
    const updated = await cartService.updateQuantity(productId, quantity);
    setCart(updated);
    return updated;
  };

  const removeFromCart = async (productId) => {
    const updated = await cartService.removeFromCart(productId);
    setCart(updated);
    return updated;
  };

  const clearCart = async () => {
    const updated = await cartService.clearCart();
    setCart(updated);
    return updated;
  };

  const value = {
    cart,
    loading,
    itemCount: cart.item_count || 0,
    addToCart,
    updateQuantity,
    removeFromCart,
    clearCart,
    refreshCart: fetchCart,
  };

  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
};

export const useCart = () => {
  const context = useContext(CartContext);
  if (!context) {
    throw new Error('useCart must be used within a CartProvider');
  }
  return context;
};
