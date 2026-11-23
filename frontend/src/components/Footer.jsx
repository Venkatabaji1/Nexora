import React from 'react';
import { Link } from 'react-router-dom';
import { ShoppingBag, ShieldCheck, Truck, RefreshCw, Headphones, Mail } from 'lucide-react';

export default function Footer() {
  return (
    <footer className="bg-slate-900 text-slate-300 pt-16 pb-12 border-t border-slate-800">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        
        {/* Value Props Bar */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-6 pb-12 border-b border-slate-800">
          <div className="flex items-center space-x-3">
            <div className="p-3 bg-brand-500/10 rounded-xl text-brand-400">
              <Truck className="w-6 h-6" />
            </div>
            <div>
              <h4 className="text-sm font-bold text-white">Free Express Delivery</h4>
              <p className="text-xs text-slate-400">On all electronics over ₹499</p>
            </div>
          </div>

          <div className="flex items-center space-x-3">
            <div className="p-3 bg-brand-500/10 rounded-xl text-brand-400">
              <ShieldCheck className="w-6 h-6" />
            </div>
            <div>
              <h4 className="text-sm font-bold text-white">100% Genuine Products</h4>
              <p className="text-xs text-slate-400">Direct from certified sellers</p>
            </div>
          </div>

          <div className="flex items-center space-x-3">
            <div className="p-3 bg-brand-500/10 rounded-xl text-brand-400">
              <RefreshCw className="w-6 h-6" />
            </div>
            <div>
              <h4 className="text-sm font-bold text-white">7 Days Easy Return</h4>
              <p className="text-xs text-slate-400">Hassle-free replacement policy</p>
            </div>
          </div>

          <div className="flex items-center space-x-3">
            <div className="p-3 bg-brand-500/10 rounded-xl text-brand-400">
              <Headphones className="w-6 h-6" />
            </div>
            <div>
              <h4 className="text-sm font-bold text-white">24/7 AI Smart Support</h4>
              <p className="text-xs text-slate-400">Always here to help you</p>
            </div>
          </div>
        </div>

        {/* Links Grid */}
        <div className="grid grid-cols-2 md:grid-cols-5 gap-8 py-12">
          
          {/* Brand Info */}
          <div className="col-span-2">
            <div className="flex items-center space-x-2">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-brand-500 to-indigo-600 flex items-center justify-center text-white">
                <ShoppingBag className="w-5 h-5" />
              </div>
              <span className="text-xl font-extrabold text-white">Nexora</span>
            </div>
            <p className="text-sm text-slate-400 mt-3 max-w-sm">
              Nexora is India's next-generation AI-powered smart electronics marketplace. Shop smarter, discover cutting-edge tech, and compare specs seamlessly.
            </p>
            <div className="mt-4 flex items-center space-x-2 text-xs text-slate-400">
              <Mail className="w-4 h-4 text-brand-400" />
              <span>support@nexora.com</span>
            </div>
          </div>

          {/* Categories */}
          <div>
            <h5 className="text-xs font-bold uppercase tracking-wider text-white mb-4">Categories</h5>
            <ul className="space-y-2 text-sm">
              <li><Link to="/products?category_id=smartphones" className="hover:text-white transition">Smartphones</Link></li>
              <li><Link to="/products?category_id=laptops" className="hover:text-white transition">Laptops</Link></li>
              <li><Link to="/products?category_id=headphones" className="hover:text-white transition">Headphones</Link></li>
              <li><Link to="/products?category_id=smartwatches" className="hover:text-white transition">Smartwatches</Link></li>
              <li><Link to="/products?category_id=computer-components" className="hover:text-white transition">Components</Link></li>
            </ul>
          </div>

          {/* Customer Service */}
          <div>
            <h5 className="text-xs font-bold uppercase tracking-wider text-white mb-4">Customer Care</h5>
            <ul className="space-y-2 text-sm">
              <li><Link to="/customer/orders" className="hover:text-white transition">Track Orders</Link></li>
              <li><Link to="/cart" className="hover:text-white transition">Shopping Cart</Link></li>
              <li><Link to="/wishlist" className="hover:text-white transition">Wishlist</Link></li>
              <li><Link to="/terms" className="hover:text-white transition">Return Policy</Link></li>
              <li><Link to="/privacy" className="hover:text-white transition">Privacy Policy</Link></li>
            </ul>
          </div>

          {/* Partner with us */}
          <div>
            <h5 className="text-xs font-bold uppercase tracking-wider text-white mb-4">Partner</h5>
            <ul className="space-y-2 text-sm">
              <li><Link to="/register-seller" className="text-brand-400 font-semibold hover:text-brand-300 transition">Sell on Nexora</Link></li>
              <li><Link to="/seller/dashboard" className="hover:text-white transition">Seller Hub</Link></li>
              <li><Link to="/admin/dashboard" className="hover:text-white transition">Admin Portal</Link></li>
              <li><span className="text-xs text-slate-500">v1.0.0 Production</span></li>
            </ul>
          </div>
        </div>

        {/* Copyright */}
        <div className="pt-8 border-t border-slate-800 text-xs text-slate-500 flex flex-col sm:flex-row justify-between items-center gap-4">
          <p>© {new Date().getFullYear()} Nexora Electronics Inc. All rights reserved.</p>
          <div className="flex space-x-6">
            <span>Security Protected by JWT & bcrypt</span>
            <span>Powered by MongoDB & Redis</span>
          </div>
        </div>
      </div>
    </footer>
  );
}
