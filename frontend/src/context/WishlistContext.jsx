import React, { createContext, useContext, useState, useEffect } from 'react';
import { cartService } from '../services/cartService';
import { useAuth } from './AuthContext';
import { useCart } from './CartContext';

const WishlistContext = createContext(null);

export const WishlistProvider = ({ children }) => {
  const { isAuthenticated } = useAuth();
  const { refreshCart } = useCart();
  const [wishlist, setWishlist] = useState({
    items: [],
    item_count: 0,
  });
  const [loading, setLoading] = useState(false);

  const fetchWishlist = async () => {
    if (!isAuthenticated) {
      setWishlist({ items: [], item_count: 0 });
      return;
    }

    try {
      setLoading(true);
      const data = await cartService.getWishlist();
      if (data) {
        setWishlist(data);
      }
    } catch (err) {
      console.error('Failed to load wishlist:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchWishlist();
  }, [isAuthenticated]);

  const addToWishlist = async (product) => {
    if (!isAuthenticated) {
      window.location.href = `/login?redirect=${encodeURIComponent(window.location.pathname)}`;
      return;
    }
    const productId = typeof product === 'object' ? product.id : product;
    const updated = await cartService.addToWishlist(productId);
    setWishlist(updated);
    return updated;
  };

  const removeFromWishlist = async (productId) => {
    const updated = await cartService.removeFromWishlist(productId);
    setWishlist(updated);
    return updated;
  };

  const isInWishlist = (productId) => {
    return wishlist.items.some((it) => it.product_id === productId);
  };

  const moveToCart = async (productId) => {
    const res = await cartService.moveToCart(productId);
    if (res?.wishlist) setWishlist(res.wishlist);
    if (refreshCart) refreshCart();
    return res;
  };

  const value = {
    wishlist,
    loading,
    itemCount: wishlist.item_count || 0,
    addToWishlist,
    removeFromWishlist,
    isInWishlist,
    moveToCart,
    refreshWishlist: fetchWishlist,
  };

  return <WishlistContext.Provider value={value}>{children}</WishlistContext.Provider>;
};

export const useWishlist = () => {
  const context = useContext(WishlistContext);
  if (!context) {
    throw new Error('useWishlist must be used within a WishlistProvider');
  }
  return context;
};
