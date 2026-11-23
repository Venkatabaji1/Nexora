import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { 
  Sparkles, 
  ArrowRight, 
  Laptop, 
  Smartphone, 
  Headphones, 
  Watch, 
  Keyboard, 
  Gamepad2, 
  Cpu, 
  Home as HomeIcon,
  Zap,
  TrendingUp,
  ShieldCheck
} from 'lucide-react';
import { productService } from '../services/productService';
import { useCart } from '../context/CartContext';
import { useWishlist } from '../context/WishlistContext';
import ProductCard from '../components/ProductCard';
import { ProductGridSkeleton } from '../components/LoadingSkeleton';

const CATEGORY_ICONS = {
  smartphones: Smartphone,
  laptops: Laptop,
  headphones: Headphones,
  smartwatches: Watch,
  'keyboards-and-mice': Keyboard,
  'gaming-accessories': Gamepad2,
  'computer-components': Cpu,
  'smart-home-devices': HomeIcon,
};

export default function HomePage({ onOpenChatbot }) {
  const { addToCart } = useCart();
  const { addToWishlist } = useWishlist();
  const [categories, setCategories] = useState([]);
  const [featuredProducts, setFeaturedProducts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadHomeData() {
      try {
        const [catsRes, prodsRes] = await Promise.all([
          productService.getCategories(),
          productService.getProducts({ limit: 8, sort_by: 'newest' }),
        ]);
        setCategories(catsRes || []);
        setFeaturedProducts(prodsRes?.products || []);
      } catch (err) {
        console.error('Failed to load homepage data:', err);
      } finally {
        setLoading(false);
      }
    }
    loadHomeData();
  }, []);

  return (
    <div className="space-y-16 pb-20">
      
      {/* Hero Section */}
      <section className="relative overflow-hidden bg-slate-950 text-white rounded-3xl mx-4 sm:mx-6 lg:mx-8 mt-4 shadow-2xl">
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_80%_80%_at_50%_-20%,rgba(14,165,233,0.25),rgba(255,255,255,0))]"></div>
        <div className="relative max-w-7xl mx-auto px-6 py-20 lg:py-28 flex flex-col items-center text-center">
          
          <div className="inline-flex items-center space-x-2 px-3.5 py-1.5 rounded-full bg-brand-500/10 border border-brand-500/30 text-brand-400 text-xs font-semibold uppercase tracking-wider mb-6 animate-pulse">
            <Sparkles className="w-3.5 h-3.5" />
            <span>AI-Driven Electronics Marketplace</span>
          </div>

          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight max-w-4xl leading-tight">
            Shop Smarter. <span className="bg-gradient-to-r from-brand-400 via-sky-300 to-indigo-400 bg-clip-text text-transparent">Discover Better.</span>
          </h1>

          <p className="mt-6 text-base sm:text-lg text-slate-300 max-w-2xl leading-relaxed">
            The next-generation electronics shopping hub. Ask our intelligent AI assistant to find the exact laptop, smartphone, or gaming gear tuned for your budget and specs.
          </p>

          <div className="mt-10 flex flex-wrap items-center justify-center gap-4">
            <Link
              to="/products"
              className="bg-brand-600 hover:bg-brand-500 text-white font-bold text-sm px-7 py-3.5 rounded-full shadow-lg shadow-brand-500/25 transition-all flex items-center space-x-2 hover:scale-105"
            >
              <span>Explore All Electronics</span>
              <ArrowRight className="w-4 h-4" />
            </Link>

            {onOpenChatbot && (
              <button
                onClick={onOpenChatbot}
                className="bg-white/10 hover:bg-white/20 text-white border border-white/20 font-bold text-sm px-6 py-3.5 rounded-full backdrop-blur-md transition-all flex items-center space-x-2"
              >
                <Sparkles className="w-4 h-4 text-yellow-300" />
                <span>Ask AI Shopping Assistant</span>
              </button>
            )}
          </div>
        </div>
      </section>

      {/* Categories Grid */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h2 className="text-2xl font-extrabold text-slate-900 tracking-tight">Popular Categories</h2>
            <p className="text-sm text-slate-500 mt-1">Browse premium gear by category</p>
          </div>
          <Link to="/products" className="text-sm font-bold text-brand-600 hover:text-brand-700 flex items-center space-x-1">
            <span>View All</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-4">
          {categories.map((cat) => {
            const Icon = CATEGORY_ICONS[cat.slug] || Cpu;
            return (
              <Link
                key={cat.id || cat.slug}
                to={`/products?category_id=${cat.slug}`}
                className="group bg-white p-4 rounded-2xl border border-slate-200/80 hover:border-brand-500/50 hover:shadow-lg transition-all flex flex-col items-center text-center"
              >
                <div className="w-12 h-12 rounded-xl bg-slate-50 group-hover:bg-brand-50 flex items-center justify-center text-slate-600 group-hover:text-brand-600 transition mb-3">
                  <Icon className="w-6 h-6" />
                </div>
                <span className="text-xs font-bold text-slate-800 group-hover:text-brand-600 transition line-clamp-1">
                  {cat.name}
                </span>
              </Link>
            );
          })}
        </div>
      </section>

      {/* Featured Electronics Catalog */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between mb-8">
          <div className="flex items-center space-x-2">
            <Zap className="w-6 h-6 text-amber-500" />
            <div>
              <h2 className="text-2xl font-extrabold text-slate-900 tracking-tight">Latest Electronics</h2>
              <p className="text-sm text-slate-500">Live products retrieved dynamically from certified sellers</p>
            </div>
          </div>
          <Link to="/products" className="text-sm font-bold text-brand-600 hover:text-brand-700 flex items-center space-x-1">
            <span>Explore Catalog</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>

        {loading ? (
          <ProductGridSkeleton count={8} />
        ) : featuredProducts.length > 0 ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
            {featuredProducts.map((product) => (
              <ProductCard 
                key={product.id} 
                product={product} 
                onAddToCart={addToCart} 
                onAddToWishlist={addToWishlist} 
              />
            ))}
          </div>
        ) : (
          <div className="bg-white rounded-3xl border border-dashed border-slate-300 p-12 text-center max-w-xl mx-auto">
            <Cpu className="w-12 h-12 text-slate-300 mx-auto mb-3" />
            <h3 className="text-base font-bold text-slate-800">Catalog is ready for live products!</h3>
            <p className="text-sm text-slate-500 mt-1 mb-5">
              Approved sellers can now log into their Seller Dashboard and add real smartphones, laptops, and components.
            </p>
            <Link
              to="/register-seller"
              className="inline-flex items-center space-x-2 bg-slate-900 text-white text-xs font-bold px-5 py-2.5 rounded-full hover:bg-brand-600 transition"
            >
              <span>Become a Seller</span>
            </Link>
          </div>
        )}
      </section>

      {/* Seller Promo CTA */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="bg-gradient-to-r from-slate-900 to-indigo-950 rounded-3xl p-8 sm:p-12 text-white flex flex-col md:flex-row items-center justify-between gap-6 shadow-xl">
          <div className="max-w-xl">
            <span className="text-xs uppercase font-extrabold tracking-widest text-brand-400">Merchant Portal</span>
            <h3 className="text-2xl sm:text-3xl font-extrabold tracking-tight mt-1">
              Start selling electronic products on Nexora
            </h3>
            <p className="text-sm text-slate-300 mt-2">
              Reach tech-savvy buyers with zero onboarding friction, verified seller credentials, and automated inventory sync.
            </p>
          </div>
          <Link
            to="/register-seller"
            className="shrink-0 bg-brand-500 hover:bg-brand-400 text-white font-bold text-sm px-6 py-3.5 rounded-full transition shadow-lg shadow-brand-500/20"
          >
            Apply for Seller Account
          </Link>
        </div>
      </section>
    </div>
  );
}
