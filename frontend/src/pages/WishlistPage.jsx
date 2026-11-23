import React from 'react';
import { Link } from 'react-router-dom';
import { Heart, ShoppingCart, Trash2, ArrowRight } from 'lucide-react';
import { useWishlist } from '../context/WishlistContext';

export default function WishlistPage() {
  const { wishlist, loading, removeFromWishlist, moveToCart } = useWishlist();
  const items = wishlist?.items || [];
  const hasItems = items.length > 0;

  if (loading && !hasItems) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 animate-pulse space-y-6">
        <div className="h-8 bg-slate-200 rounded w-1/4"></div>
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="aspect-square bg-slate-200 rounded-2xl"></div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      
      {/* Header */}
      <div className="flex items-center justify-between pb-6 border-b border-slate-200">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight flex items-center space-x-3">
            <Heart className="w-8 h-8 text-rose-500 fill-rose-500" />
            <span>My Wishlist</span>
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            {hasItems ? `${items.length} saved electronics ready to purchase` : 'Your wishlist is currently empty'}
          </p>
        </div>

        <Link to="/products" className="text-xs font-bold text-brand-600 hover:underline">
          Continue Shopping
        </Link>
      </div>

      {!hasItems ? (
        <div className="bg-white rounded-3xl border border-dashed border-slate-300 p-16 text-center max-w-lg mx-auto space-y-5">
          <div className="w-16 h-16 rounded-full bg-rose-50 text-rose-400 flex items-center justify-center mx-auto">
            <Heart className="w-8 h-8" />
          </div>
          <div>
            <h2 className="text-lg font-bold text-slate-800">Your Wishlist is Empty</h2>
            <p className="text-xs text-slate-500 mt-1">
              Save your favorite gadgets and monitors to track prices and buy later.
            </p>
          </div>
          <Link
            to="/products"
            className="inline-flex items-center space-x-2 bg-slate-900 hover:bg-brand-600 text-white font-bold text-xs px-6 py-3 rounded-full transition shadow-md"
          >
            <span>Explore Electronics</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
          {items.map((item) => (
            <div
              key={item.product_id}
              className="bg-white rounded-2xl border border-slate-200/80 p-4 shadow-sm hover:shadow-lg transition-all flex flex-col overflow-hidden relative group"
            >
              {/* Remove button */}
              <button
                onClick={() => removeFromWishlist(item.product_id)}
                className="absolute top-3 right-3 z-10 w-8 h-8 rounded-full bg-white/90 shadow-sm flex items-center justify-center text-slate-400 hover:text-rose-600 transition"
                title="Remove from Wishlist"
              >
                <Trash2 className="w-4 h-4" />
              </button>

              {/* Thumbnail */}
              <Link
                to={`/products/${item.product_id}`}
                className="aspect-square w-full bg-slate-50 rounded-xl p-4 flex items-center justify-center overflow-hidden mb-3"
              >
                <img
                  src={item.image || 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&q=80'}
                  alt={item.title}
                  className="object-contain w-full h-full group-hover:scale-105 transition-transform"
                />
              </Link>

              {/* Title & Brand */}
              <div className="flex-1 flex flex-col">
                <span className="text-[10px] font-bold uppercase tracking-wider text-brand-600 mb-1">
                  {item.brand}
                </span>
                <Link to={`/products/${item.product_id}`}>
                  <h3 className="text-xs font-bold text-slate-900 group-hover:text-brand-600 transition line-clamp-2 leading-snug">
                    {item.title}
                  </h3>
                </Link>

                {/* Price */}
                <div className="mt-2 flex items-baseline space-x-1.5">
                  <span className="text-base font-extrabold text-slate-900">
                    ₹{Number(item.final_price).toLocaleString('en-IN')}
                  </span>
                  {item.discount_percent > 0 && (
                    <span className="text-xs text-slate-400 line-through">
                      ₹{Number(item.price).toLocaleString('en-IN')}
                    </span>
                  )}
                </div>

                <div className="mt-1 mb-4">
                  {item.in_stock ? (
                    <span className="text-[10px] font-bold text-emerald-600">In Stock</span>
                  ) : (
                    <span className="text-[10px] font-bold text-rose-500">Out of Stock</span>
                  )}
                </div>

                {/* Move to Cart */}
                <button
                  disabled={!item.in_stock}
                  onClick={() => moveToCart(item.product_id)}
                  className="mt-auto w-full bg-slate-900 hover:bg-brand-600 text-white text-xs font-bold py-2.5 px-4 rounded-xl shadow-sm transition disabled:opacity-40 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
                >
                  <ShoppingCart className="w-3.5 h-3.5" />
                  <span>Move to Cart</span>
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
