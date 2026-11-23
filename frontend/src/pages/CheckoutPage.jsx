import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { 
  ShieldCheck, 
  Truck, 
  CreditCard, 
  Banknote, 
  AlertCircle, 
  ArrowLeft, 
  CheckCircle2 
} from 'lucide-react';
import { useCart } from '../context/CartContext';
import { useAuth } from '../context/AuthContext';
import { orderService } from '../services/orderService';

export default function CheckoutPage() {
  const { cart, refreshCart } = useCart();
  const { user } = useAuth();
  const navigate = useNavigate();

  const [shippingAddress, setShippingAddress] = useState({
    full_name: user?.name || '',
    phone: user?.phone || '',
    street_address: '',
    city: '',
    state: '',
    postal_code: '',
    country: 'India',
  });

  const [paymentMethod, setPaymentMethod] = useState('Cash on Delivery');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const items = cart?.items || [];
  const hasItems = items.length > 0;

  const handleInputChange = (e) => {
    setShippingAddress({
      ...shippingAddress,
      [e.target.name]: e.target.value,
    });
  };

  const handlePlaceOrder = async (e) => {
    e.preventDefault();
    setError('');

    if (!hasItems) {
      setError('Your shopping cart is empty.');
      return;
    }

    setLoading(true);
    try {
      const order = await orderService.checkout(shippingAddress, paymentMethod);
      if (order && order.order_number) {
        if (refreshCart) refreshCart();
        navigate(`/order-success/${order.order_number}`, { state: { order } });
      }
    } catch (err) {
      setError(
        err.response?.data?.detail || err.message || 'Checkout failed. Please try again.'
      );
    } finally {
      setLoading(false);
    }
  };

  if (!hasItems) {
    return (
      <div className="max-w-md mx-auto my-20 p-8 bg-white rounded-3xl text-center border border-slate-200">
        <AlertCircle className="w-12 h-12 text-amber-500 mx-auto mb-3" />
        <h2 className="text-lg font-bold text-slate-800">Your Cart is Empty</h2>
        <p className="text-xs text-slate-500 mt-1 mb-5">Please add items to your cart before proceeding to checkout.</p>
        <Link to="/products" className="text-xs font-bold bg-brand-600 text-white px-5 py-2.5 rounded-full">
          Browse Products
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      
      {/* Header */}
      <div className="pb-4 border-b border-slate-200">
        <Link to="/cart" className="inline-flex items-center space-x-1.5 text-xs font-bold text-slate-500 hover:text-brand-600 mb-2">
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Shopping Cart</span>
        </Link>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">Checkout & Shipping</h1>
        <p className="text-xs text-slate-500 mt-1">Review your delivery address and confirm your electronic gear order</p>
      </div>

      {error && (
        <div className="p-4 bg-rose-50 border border-rose-200 text-rose-700 text-xs rounded-2xl flex items-center space-x-2">
          <AlertCircle className="w-5 h-5 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <form onSubmit={handlePlaceOrder} className="grid grid-cols-1 lg:grid-cols-3 gap-8 items-start">
        
        {/* Left Column: Delivery Address & Payment Method */}
        <div className="lg:col-span-2 space-y-6">
          
          {/* Section 1: Shipping Address */}
          <div className="bg-white rounded-3xl border border-slate-200/80 p-6 sm:p-8 shadow-sm space-y-4">
            <h2 className="text-base font-extrabold text-slate-900 flex items-center space-x-2">
              <Truck className="w-5 h-5 text-brand-600" />
              <span>1. Delivery Address</span>
            </h2>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="text-xs font-bold text-slate-700 block mb-1">Full Name</label>
                <input
                  type="text"
                  name="full_name"
                  required
                  value={shippingAddress.full_name}
                  onChange={handleInputChange}
                  placeholder="Ananya Sen"
                  className="w-full bg-slate-50 border border-slate-200 text-xs rounded-xl p-3 focus:outline-none focus:border-brand-500"
                />
              </div>

              <div>
                <label className="text-xs font-bold text-slate-700 block mb-1">Phone Number</label>
                <input
                  type="tel"
                  name="phone"
                  required
                  value={shippingAddress.phone}
                  onChange={handleInputChange}
                  placeholder="+91-9876543210"
                  className="w-full bg-slate-50 border border-slate-200 text-xs rounded-xl p-3 focus:outline-none focus:border-brand-500"
                />
              </div>
            </div>

            <div>
              <label className="text-xs font-bold text-slate-700 block mb-1">Street Address</label>
              <input
                type="text"
                name="street_address"
                required
                value={shippingAddress.street_address}
                onChange={handleInputChange}
                placeholder="Apartment, Studio, Floor, Street Address"
                className="w-full bg-slate-50 border border-slate-200 text-xs rounded-xl p-3 focus:outline-none focus:border-brand-500"
              />
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div>
                <label className="text-xs font-bold text-slate-700 block mb-1">City</label>
                <input
                  type="text"
                  name="city"
                  required
                  value={shippingAddress.city}
                  onChange={handleInputChange}
                  placeholder="Bengaluru"
                  className="w-full bg-slate-50 border border-slate-200 text-xs rounded-xl p-3 focus:outline-none focus:border-brand-500"
                />
              </div>

              <div>
                <label className="text-xs font-bold text-slate-700 block mb-1">State</label>
                <input
                  type="text"
                  name="state"
                  required
                  value={shippingAddress.state}
                  onChange={handleInputChange}
                  placeholder="Karnataka"
                  className="w-full bg-slate-50 border border-slate-200 text-xs rounded-xl p-3 focus:outline-none focus:border-brand-500"
                />
              </div>

              <div>
                <label className="text-xs font-bold text-slate-700 block mb-1">PIN Code</label>
                <input
                  type="text"
                  name="postal_code"
                  required
                  value={shippingAddress.postal_code}
                  onChange={handleInputChange}
                  placeholder="560103"
                  className="w-full bg-slate-50 border border-slate-200 text-xs rounded-xl p-3 focus:outline-none focus:border-brand-500"
                />
              </div>
            </div>
          </div>

          {/* Section 2: Payment Options */}
          <div className="bg-white rounded-3xl border border-slate-200/80 p-6 sm:p-8 shadow-sm space-y-4">
            <h2 className="text-base font-extrabold text-slate-900 flex items-center space-x-2">
              <Banknote className="w-5 h-5 text-emerald-600" />
              <span>2. Payment Method</span>
            </h2>

            <div className="space-y-3">
              {/* Option: Cash on Delivery (Active Default) */}
              <label className={`flex items-start p-4 rounded-2xl border-2 cursor-pointer transition ${
                paymentMethod === 'Cash on Delivery'
                  ? 'border-brand-600 bg-brand-50/40'
                  : 'border-slate-200 hover:border-slate-300'
              }`}>
                <input
                  type="radio"
                  name="payment_method"
                  value="Cash on Delivery"
                  checked={paymentMethod === 'Cash on Delivery'}
                  onChange={(e) => setPaymentMethod(e.target.value)}
                  className="mt-1 text-brand-600 focus:ring-brand-500"
                />
                <div className="ml-3">
                  <span className="text-xs font-bold text-slate-900 block">Cash on Delivery (COD)</span>
                  <p className="text-[11px] text-slate-500 mt-0.5">
                    Pay securely in cash or UPI to the delivery courier when your electronic items arrive.
                  </p>
                </div>
              </label>

              {/* Option: Online Payment (Structured for Future Gateway Integration) */}
              <label className="flex items-start p-4 rounded-2xl border border-slate-200 bg-slate-50/60 opacity-60 cursor-not-allowed">
                <input
                  type="radio"
                  name="payment_method"
                  disabled
                  className="mt-1 text-slate-400"
                />
                <div className="ml-3">
                  <div className="flex items-center space-x-2">
                    <span className="text-xs font-bold text-slate-700">Online UPI / Card Payment (Razorpay)</span>
                    <span className="bg-amber-100 text-amber-800 text-[9px] font-bold uppercase px-2 py-0.5 rounded-full">
                      Coming Soon
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-500 mt-0.5">
                    Razorpay test-mode integration will be enabled in upcoming release.
                  </p>
                </div>
              </label>
            </div>
          </div>
        </div>

        {/* Right Column: Order Review */}
        <div className="lg:col-span-1 bg-white rounded-3xl border border-slate-200/80 p-6 shadow-sm space-y-6 sticky top-24">
          <h2 className="text-base font-extrabold text-slate-900 pb-3 border-b border-slate-100">
            Order Review ({cart.item_count} items)
          </h2>

          <div className="space-y-3 max-h-60 overflow-y-auto pr-1">
            {items.map((it) => (
              <div key={it.product_id} className="flex items-center space-x-3 text-xs">
                <div className="w-12 h-12 bg-slate-50 rounded-xl p-1 shrink-0 border border-slate-100 flex items-center justify-center">
                  <img src={it.image || 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=100&q=80'} alt="" className="object-contain w-full h-full" />
                </div>
                <div className="flex-1 truncate">
                  <p className="font-bold text-slate-900 truncate">{it.title}</p>
                  <p className="text-slate-400">Qty: {it.quantity} × ₹{Number(it.final_price).toLocaleString('en-IN')}</p>
                </div>
                <span className="font-bold text-slate-900">₹{Number(it.subtotal).toLocaleString('en-IN')}</span>
              </div>
            ))}
          </div>

          <div className="pt-4 border-t border-slate-100 space-y-2.5 text-xs text-slate-600">
            <div className="flex justify-between">
              <span>Subtotal</span>
              <span className="font-bold text-slate-800">₹{Number(cart.subtotal).toLocaleString('en-IN')}</span>
            </div>
            {cart.discount_total > 0 && (
              <div className="flex justify-between text-emerald-600 font-semibold">
                <span>Savings</span>
                <span>-₹{Number(cart.discount_total).toLocaleString('en-IN')}</span>
              </div>
            )}
            <div className="flex justify-between">
              <span>Delivery</span>
              <span className="font-bold text-slate-800">
                {cart.shipping_fee === 0 ? <span className="text-emerald-600">FREE</span> : `₹${cart.shipping_fee}`}
              </span>
            </div>
            <div className="pt-3 border-t border-slate-200 flex justify-between items-baseline text-sm">
              <span className="font-extrabold text-slate-900">Total Due</span>
              <span className="text-2xl font-extrabold text-slate-900">
                ₹{Number(cart.final_total).toLocaleString('en-IN')}
              </span>
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs py-3.5 rounded-xl shadow-lg shadow-brand-500/25 transition disabled:opacity-50"
          >
            {loading ? 'Processing Order...' : 'Confirm & Place Order'}
          </button>
        </div>
      </form>
    </div>
  );
}
