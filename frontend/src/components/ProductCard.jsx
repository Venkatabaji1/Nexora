import React from 'react';
import { Link } from 'react-router-dom';
import { ShoppingCart, Heart, Zap } from 'lucide-react';
import RatingStars from './RatingStars';

export default function ProductCard({ product, onAddToCart, onAddToWishlist }) {
  if (!product) return null;

  const {
    id,
    title,
    brand,
    price,
    discount_percent,
    final_price,
    images,
    in_stock,
    average_rating,
    review_count,
    category_id,
  } = product;

  const imageUrl = images && images.length > 0 ? images[0] : 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500&q=80';
  const hasDiscount = discount_percent > 0;

  return (
    <div className="group bg-white rounded-2xl border border-slate-200/80 hover:border-brand-500/50 hover:shadow-xl hover:shadow-brand-500/5 transition-all duration-300 flex flex-col overflow-hidden relative">
      
      {/* Badges */}
      <div className="absolute top-3 left-3 z-10 flex flex-col gap-1.5">
        {hasDiscount && (
          <span className="bg-rose-500 text-white text-[10px] font-extrabold uppercase px-2 py-0.5 rounded-full shadow-sm">
            {discount_percent}% OFF
          </span>
        )}
        {!in_stock && (
          <span className="bg-slate-800 text-white text-[10px] font-bold uppercase px-2 py-0.5 rounded-full">
            Out of Stock
          </span>
        )}
      </div>

      {/* Wishlist Button */}
      <button
        onClick={(e) => {
          e.preventDefault();
          onAddToWishlist && onAddToWishlist(product);
        }}
        className="absolute top-3 right-3 z-10 w-8 h-8 rounded-full bg-white/90 backdrop-blur-sm shadow-sm flex items-center justify-center text-slate-400 hover:text-rose-500 hover:bg-white transition"
        title="Add to Wishlist"
      >
        <Heart className="w-4 h-4" />
      </button>

      {/* Product Image */}
      <Link to={`/products/${id}`} className="aspect-square w-full bg-slate-50 flex items-center justify-center p-6 overflow-hidden">
        <img
          src={imageUrl}
          alt={title}
          className="object-contain w-full h-full group-hover:scale-105 transition-transform duration-300"
          loading="lazy"
          onError={(e) => {
            e.target.onerror = null;
            e.target.src = 'https://images.unsplash.com/photo-1526738549149-8e07eca6c147?w=500&q=80';
          }}
        />
      </Link>

      {/* Details Container */}
      <div className="p-4 flex flex-col flex-1">
        
        {/* Brand & Category */}
        <div className="flex items-center justify-between text-xs text-slate-400 mb-1">
          <span className="font-semibold uppercase tracking-wider text-brand-600">{brand}</span>
          <span className="capitalize">{category_id?.replace('-', ' ')}</span>
        </div>

        {/* Title */}
        <Link to={`/products/${id}`} className="block flex-1">
          <h3 className="text-sm font-semibold text-slate-900 group-hover:text-brand-600 transition line-clamp-2 leading-snug">
            {title}
          </h3>
        </Link>

        {/* Rating */}
        <div className="mt-2">
          <RatingStars rating={average_rating} reviewCount={review_count} />
        </div>

        {/* Price & Action */}
        <div className="mt-3 pt-3 border-t border-slate-100 flex items-center justify-between">
          <div>
            <div className="flex items-baseline space-x-1.5">
              <span className="text-lg font-extrabold text-slate-900">
                ₹{Number(final_price || price).toLocaleString('en-IN')}
              </span>
              {hasDiscount && (
                <span className="text-xs text-slate-400 line-through">
                  ₹{Number(price).toLocaleString('en-IN')}
                </span>
              )}
            </div>
            {in_stock ? (
              <span className="text-[11px] font-semibold text-emerald-600 flex items-center">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 inline-block mr-1"></span>
                In Stock
              </span>
            ) : (
              <span className="text-[11px] font-semibold text-rose-500">
                Unavailable
              </span>
            )}
          </div>

          <button
            onClick={() => onAddToCart && onAddToCart(product)}
            disabled={!in_stock}
            className={`p-2.5 rounded-xl transition flex items-center justify-center ${
              in_stock
                ? 'bg-slate-900 hover:bg-brand-600 text-white shadow-sm'
                : 'bg-slate-100 text-slate-300 cursor-not-allowed'
            }`}
            title={in_stock ? 'Add to Cart' : 'Out of Stock'}
          >
            <ShoppingCart className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
}
