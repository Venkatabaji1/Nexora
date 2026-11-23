import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Search, SlidersHorizontal } from 'lucide-react';
import { productService } from '../services/productService';
import { useCart } from '../context/CartContext';
import { useWishlist } from '../context/WishlistContext';
import ProductCard from '../components/ProductCard';
import FilterSidebar from '../components/FilterSidebar';
import { ProductGridSkeleton } from '../components/LoadingSkeleton';

export default function CatalogPage() {
  const { addToCart } = useCart();
  const { addToWishlist } = useWishlist();
  const [searchParams, setSearchParams] = useSearchParams();

  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(true);

  // Filters State
  const search = searchParams.get('search') || '';
  const selectedCategory = searchParams.get('category_id') || '';
  const minPrice = searchParams.get('min_price') || '';
  const maxPrice = searchParams.get('max_price') || '';
  const inStockOnly = searchParams.get('in_stock_only') === 'true';
  const sortBy = searchParams.get('sort_by') || 'newest';
  const page = parseInt(searchParams.get('page') || '1', 10);

  // Load Categories once
  useEffect(() => {
    productService.getCategories().then((res) => setCategories(res || []));
  }, []);

  // Fetch Products whenever filters change
  useEffect(() => {
    async function fetchProducts() {
      setLoading(true);
      try {
        const params = {
          page,
          limit: 12,
          sort_by: sortBy,
        };
        if (search) params.search = search;
        if (selectedCategory) params.category_id = selectedCategory;
        if (minPrice) params.min_price = minPrice;
        if (maxPrice) params.max_price = maxPrice;
        if (inStockOnly) params.in_stock_only = true;

        const data = await productService.getProducts(params);
        setProducts(data?.products || []);
        setTotal(data?.total || 0);
        setTotalPages(data?.total_pages || 1);
      } catch (err) {
        console.error('Failed to fetch products:', err);
      } finally {
        setLoading(false);
      }
    }
    fetchProducts();
  }, [search, selectedCategory, minPrice, maxPrice, inStockOnly, sortBy, page]);

  // Filter Update Handlers
  const updateFilter = (key, value) => {
    const newParams = new URLSearchParams(searchParams);
    if (value) {
      newParams.set(key, value);
    } else {
      newParams.delete(key);
    }
    newParams.set('page', '1'); // Reset to page 1 on filter change
    setSearchParams(newParams);
  };

  const handleResetFilters = () => {
    setSearchParams(new URLSearchParams());
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      
      {/* Top Header Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-6 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">Electronics Catalog</h1>
          <p className="text-xs text-slate-500 mt-1">
            Showing {products.length} of {total} products
            {selectedCategory && ` in "${selectedCategory.replace('-', ' ')}"`}
            {search && ` for "${search}"`}
          </p>
        </div>

        {/* Sort Selector */}
        <div className="flex items-center space-x-3 self-end sm:self-auto">
          <label className="text-xs font-semibold text-slate-500">Sort by:</label>
          <select
            value={sortBy}
            onChange={(e) => updateFilter('sort_by', e.target.value)}
            className="bg-white border border-slate-200 text-xs font-medium rounded-xl px-3 py-2 focus:outline-none focus:border-brand-500"
          >
            <option value="newest">Newest Arrivals</option>
            <option value="price_asc">Price: Low to High</option>
            <option value="price_desc">Price: High to Low</option>
            <option value="rating">Customer Rating</option>
          </select>
        </div>
      </div>

      {/* Main Layout Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-8 items-start">
        
        {/* Left Filter Sidebar */}
        <div className="lg:col-span-1">
          <FilterSidebar
            categories={categories}
            selectedCategory={selectedCategory}
            onSelectCategory={(slug) => updateFilter('category_id', slug)}
            minPrice={minPrice}
            maxPrice={maxPrice}
            onPriceChange={(min, max) => {
              const newParams = new URLSearchParams(searchParams);
              if (min) newParams.set('min_price', min); else newParams.delete('min_price');
              if (max) newParams.set('max_price', max); else newParams.delete('max_price');
              newParams.set('page', '1');
              setSearchParams(newParams);
            }}
            inStockOnly={inStockOnly}
            onToggleInStock={(checked) => updateFilter('in_stock_only', checked ? 'true' : '')}
            onResetFilters={handleResetFilters}
          />
        </div>

        {/* Right Products Catalog */}
        <div className="lg:col-span-3 space-y-6">
          {loading ? (
            <ProductGridSkeleton count={6} />
          ) : products.length > 0 ? (
            <>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
                {products.map((p) => (
                  <ProductCard 
                    key={p.id} 
                    product={p} 
                    onAddToCart={addToCart} 
                    onAddToWishlist={addToWishlist} 
                  />
                ))}
              </div>

              {/* Pagination Controls */}
              {totalPages > 1 && (
                <div className="flex items-center justify-center space-x-2 pt-8">
                  <button
                    disabled={page <= 1}
                    onClick={() => updateFilter('page', (page - 1).toString())}
                    className="px-4 py-2 rounded-xl text-xs font-semibold bg-white border border-slate-200 text-slate-700 hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed transition"
                  >
                    Previous
                  </button>
                  <span className="text-xs font-bold text-slate-600 px-3">
                    Page {page} of {totalPages}
                  </span>
                  <button
                    disabled={page >= totalPages}
                    onClick={() => updateFilter('page', (page + 1).toString())}
                    className="px-4 py-2 rounded-xl text-xs font-semibold bg-white border border-slate-200 text-slate-700 hover:bg-slate-50 disabled:opacity-40 disabled:cursor-not-allowed transition"
                  >
                    Next
                  </button>
                </div>
              )}
            </>
          ) : (
            <div className="bg-white rounded-3xl border border-dashed border-slate-300 p-12 text-center">
              <Search className="w-10 h-10 text-slate-300 mx-auto mb-3" />
              <h3 className="text-base font-bold text-slate-800">No matching products found</h3>
              <p className="text-xs text-slate-500 mt-1 mb-4">
                Try adjusting your search terms, broadening the price range, or clearing filters.
              </p>
              <button
                onClick={handleResetFilters}
                className="text-xs font-bold bg-slate-900 text-white px-4 py-2 rounded-full hover:bg-brand-600 transition"
              >
                Clear All Filters
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
