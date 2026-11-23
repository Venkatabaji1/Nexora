import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { 
  ShoppingCart, 
  Trash2, 
  ArrowRight, 
  ShieldCheck, 
  Truck, 
  AlertTriangle,
  ArrowLeft 
} from 'lucide-react';
import { useCart } from '../context/CartContext';

export default function CartPage() {
  const { cart, loading, updateQuantity, removeFromCart, clearCart } = useCart();
  const navigate = useNavigate();

  const items = cart?.items || [];
  const hasItems = items.length > 0;

  if (loading && !hasItems) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 animate-pulse space-y-6">
        <div className="h-8 bg-slate-200 rounded w-1/4"></div>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2 space-y-4">
            <div className="h-28 bg-slate-200 rounded-2xl"></div>
            <div className="h-28 bg-slate-200 rounded-2xl"></div>
          </div>
          <div className="h-64 bg-slate-200 rounded-2xl"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-6 border-b border-slate-200 gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight flex items-center space-x-3">
            <ShoppingCart className="w-8 h-8 text-brand-600" />
            <span>Shopping Cart</span>
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            {hasItems ? `${cart.item_count} items currently reserved in your cart` : 'Your cart is currently empty'}
          </p>
        </div>

        {hasItems && (
          <button
            onClick={clearCart}
            className="text-xs font-semibold text-rose-600 hover:text-rose-700 hover:underline flex items-center space-x-1 self-start sm:self-auto"
          >
            <Trash2 className="w-3.5 h-3.5" />
            <span>Clear Entire Cart</span>
          </button>
        )}
      </div>

      {!hasItems ? (
        <div className="bg-white rounded-3xl border border-dashed border-slate-300 p-16 text-center max-w-lg mx-auto space-y-5">
          <div className="w-16 h-16 rounded-full bg-slate-100 text-slate-400 flex items-center justify-center mx-auto">
            <ShoppingCart className="w-8 h-8" />
          </div>
          <div>
            <h2 className="text-lg font-bold text-slate-800">Your Shopping Cart is Empty</h2>
            <p className="text-xs text-slate-500 mt-1">
              Explore smartphones, laptops, audio gear, and PC components.
            </p>
          </div>
          <Link
            to="/products"
            className="inline-flex items-center space-x-2 bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs px-6 py-3 rounded-full shadow-lg shadow-brand-500/20 transition"
          >
            <span>Explore Electronics Catalog</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 items-start">
          
          {/* Items List (Left Column) */}
          <div className="lg:col-span-2 space-y-4">
            {items.map((item) => (
              <div
                key={item.product_id}
                className="bg-white rounded-2xl border border-slate-200/80 p-4 sm:p-5 flex flex-col sm:flex-row items-center gap-4 shadow-sm hover:border-slate-300 transition"
              >
                {/* Product Thumbnail */}
                <Link
                  to={`/products/${item.product_id}`}
                  className="w-24 h-24 shrink-0 bg-slate-50 rounded-xl p-2 flex items-center justify-center overflow-hidden border border-slate-100"
                >
                  <img
                    src={item.image || 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=200&q=80'}
                    alt={item.title}
                    className="object-contain w-full h-full"
                  />
                </Link>

                {/* Info */}
                <div className="flex-1 text-center sm:text-left space-y-1">
                  <span className="text-[10px] font-bold uppercase tracking-wider text-brand-600">{item.brand}</span>
                  <Link to={`/products/${item.product_id}`} className="block">
                    <h3 className="text-sm font-bold text-slate-900 hover:text-brand-600 transition line-clamp-2">
                      {item.title}
                    </h3>
                  </Link>

                  <div className="flex items-baseline justify-center sm:justify-start space-x-2 pt-1">
                    <span className="text-base font-extrabold text-slate-900">
                      ₹{Number(item.final_price).toLocaleString('en-IN')}
                    </span>
                    {item.discount_percent > 0 && (
                      <span className="text-xs text-slate-400 line-through">
                        ₹{Number(item.price).toLocaleString('en-IN')}
                      </span>
                    )}
                  </div>

                  {!item.is_available && (
                    <div className="flex items-center space-x-1 text-xs text-amber-600 font-semibold pt-1">
                      <AlertTriangle className="w-3.5 h-3.5" />
                      <span>Only {item.stock} units remaining in stock</span>
                    </div>
                  )}
                </div>

                {/* Quantity Controls & Total */}
                <div className="flex sm:flex-col items-center sm:items-end justify-between w-full sm:w-auto gap-3 pt-3 sm:pt-0 border-t sm:border-t-0 border-slate-100">
                  <div className="flex items-center border border-slate-200 rounded-xl bg-slate-50">
                    <button
                      onClick={() => updateQuantity(item.product_id, item.quantity - 1)}
                      className="px-2.5 py-1 text-xs font-bold text-slate-600 hover:bg-slate-200 rounded-l-xl transition"
                    >
                      -
                    </button>
                    <span className="px-3 py-1 text-xs font-extrabold text-slate-900 bg-white">
                      {item.quantity}
                    </span>
                    <button
                      disabled={item.quantity >= item.stock}
                      onClick={() => updateQuantity(item.product_id, item.quantity + 1)}
                      className="px-2.5 py-1 text-xs font-bold text-slate-600 hover:bg-slate-200 rounded-r-xl transition disabled:opacity-30"
                    >
                      +
                    </button>
                  </div>

                  <span className="text-sm font-extrabold text-slate-900">
                    ₹{Number(item.subtotal).toLocaleString('en-IN')}
                  </span>

                  <button
                    onClick={() => removeFromCart(item.product_id)}
                    className="p-1.5 text-slate-400 hover:text-rose-600 hover:bg-rose-50 rounded-lg transition"
                    title="Remove Item"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>

          {/* Order Summary Card (Right Column) */}
          <div className="lg:col-span-1 bg-white rounded-3xl border border-slate-200/80 p-6 shadow-sm space-y-6 sticky top-24">
            <h2 className="text-base font-extrabold text-slate-900 pb-3 border-b border-slate-100">
              Order Summary
            </h2>

            <div className="space-y-3 text-xs text-slate-600">
              <div className="flex justify-between">
                <span>Original Subtotal</span>
                <span className="font-semibold text-slate-800">
                  ₹{Number(cart.subtotal).toLocaleString('en-IN')}
                </span>
              </div>

              {cart.discount_total > 0 && (
                <div className="flex justify-between text-emerald-600 font-medium">
                  <span>Product Savings</span>
                  <span>-₹{Number(cart.discount_total).toLocaleString('en-IN')}</span>
                </div>
              )}

              <div className="flex justify-between">
                <span>Standard Delivery</span>
                <span className="font-semibold text-slate-800">
                  {cart.shipping_fee === 0 ? (
                    <span className="text-emerald-600 uppercase font-bold text-[11px]">Free</span>
                  ) : (
                    `₹${cart.shipping_fee}`
                  )}
                </span>
              </div>

              {cart.shipping_fee > 0 && (
                <p className="text-[10px] text-brand-600 bg-brand-50 p-2 rounded-lg font-medium">
                  Add ₹{Number(499 - (cart.subtotal - cart.discount_total)).toFixed(0)} more for FREE Delivery!
                </p>
              )}

              <div className="pt-3 border-t border-slate-200 flex justify-between items-baseline text-sm">
                <span className="font-extrabold text-slate-900">Final Total</span>
                <span className="text-xl font-extrabold text-slate-900">
                  ₹{Number(cart.final_total).toLocaleString('en-IN')}
                </span>
              </div>
            </div>

            <button
              onClick={() => navigate('/checkout')}
              className="w-full bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs py-3.5 rounded-xl shadow-lg shadow-brand-500/25 transition flex items-center justify-center space-x-2"
            >
              <span>Proceed to Checkout</span>
              <ArrowRight className="w-4 h-4" />
            </button>

            <div className="pt-4 border-t border-slate-100 space-y-2 text-[11px] text-slate-400">
              <div className="flex items-center space-x-2">
                <ShieldCheck className="w-4 h-4 text-emerald-600 shrink-0" />
                <span>100% Secure Checkout with Real Stock Reservation</span>
              </div>
              <div className="flex items-center space-x-2">
                <Truck className="w-4 h-4 text-brand-600 shrink-0" />
                <span>Cash on Delivery (COD) Available</span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
