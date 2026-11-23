import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { 
  ShoppingCart, 
  Heart, 
  ShieldCheck, 
  Truck, 
  ArrowLeft, 
  Star, 
  Check, 
  AlertCircle,
  Sparkles 
} from 'lucide-react';
import { productService } from '../services/productService';
import { aiService } from '../services/aiService';
import { useAuth } from '../context/AuthContext';
import RatingStars from '../components/RatingStars';

export default function ProductDetailPage({ onAddToCart }) {
  const { id } = useParams();
  const { user, isAuthenticated } = useAuth();

  const [product, setProduct] = useState(null);
  const [reviews, setReviews] = useState([]);
  const [similarProducts, setSimilarProducts] = useState([]);
  const [selectedImage, setSelectedImage] = useState(0);
  const [quantity, setQuantity] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Review Form State
  const [reviewRating, setReviewRating] = useState(5);
  const [reviewComment, setReviewComment] = useState('');
  const [submittingReview, setSubmittingReview] = useState(false);
  const [reviewFeedback, setReviewFeedback] = useState({ error: '', success: '' });

  useEffect(() => {
    async function loadProduct() {
      setLoading(true);
      try {
        const [prod, revs, recs] = await Promise.all([
          productService.getProductById(id),
          productService.getReviews(id),
          aiService.getRecommendations(id, 4).catch(() => null),
        ]);
        setProduct(prod);
        setReviews(revs || []);
        if (recs?.products) {
          setSimilarProducts(recs.products);
        }
      } catch (err) {
        setError('Product not found or unavailable.');
      } finally {
        setLoading(false);
      }
    }
    loadProduct();
  }, [id]);

  const handleReviewSubmit = async (e) => {
    e.preventDefault();
    setReviewFeedback({ error: '', success: '' });
    setSubmittingReview(true);

    try {
      const res = await productService.submitReview(id, {
        rating: reviewRating,
        comment: reviewComment,
      });
      setReviewFeedback({ error: '', success: 'Review submitted successfully!' });
      setReviewComment('');
      // Reload reviews and updated product rating
      const [updatedProd, updatedRevs] = await Promise.all([
        productService.getProductById(id),
        productService.getReviews(id),
      ]);
      setProduct(updatedProd);
      setReviews(updatedRevs || []);
    } catch (err) {
      setReviewFeedback({
        error: err.response?.data?.detail || 'Failed to submit review.',
        success: '',
      });
    } finally {
      setSubmittingReview(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 animate-pulse space-y-8">
        <div className="h-4 bg-slate-200 rounded w-1/4"></div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-12">
          <div className="aspect-square bg-slate-200 rounded-3xl"></div>
          <div className="space-y-4">
            <div className="h-8 bg-slate-200 rounded w-3/4"></div>
            <div className="h-4 bg-slate-200 rounded w-1/4"></div>
            <div className="h-10 bg-slate-200 rounded w-1/3"></div>
            <div className="h-32 bg-slate-200 rounded"></div>
          </div>
        </div>
      </div>
    );
  }

  if (error || !product) {
    return (
      <div className="max-w-md mx-auto my-20 p-8 bg-white rounded-3xl text-center border border-slate-200">
        <AlertCircle className="w-12 h-12 text-rose-500 mx-auto mb-3" />
        <h2 className="text-lg font-bold text-slate-800">Product Not Found</h2>
        <p className="text-xs text-slate-500 mt-1 mb-5">The item you are looking for does not exist or was removed.</p>
        <Link to="/products" className="text-xs font-bold bg-brand-600 text-white px-5 py-2.5 rounded-full">
          Back to Catalog
        </Link>
      </div>
    );
  }

  const {
    title,
    brand,
    description,
    price,
    discount_percent,
    final_price,
    stock,
    in_stock,
    images = [],
    specifications = {},
    average_rating,
    review_count,
    category_id,
  } = product;

  const currentImage = images[selectedImage] || 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=800&q=80';

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-12">
      
      {/* Breadcrumb */}
      <nav className="flex items-center space-x-2 text-xs font-medium text-slate-400">
        <Link to="/" className="hover:text-slate-900 transition">Home</Link>
        <span>/</span>
        <Link to={`/products?category_id=${category_id}`} className="hover:text-slate-900 capitalize transition">
          {category_id?.replace('-', ' ')}
        </Link>
        <span>/</span>
        <span className="text-slate-700 truncate max-w-xs">{title}</span>
      </nav>

      {/* Main Product Showcase */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-start">
        
        {/* Left: Image Gallery */}
        <div className="space-y-4">
          <div className="aspect-square w-full bg-white rounded-3xl border border-slate-200/80 p-8 flex items-center justify-center overflow-hidden shadow-sm">
            <img
              src={currentImage}
              alt={title}
              className="object-contain w-full h-full max-h-[460px] transition-transform duration-300 hover:scale-105"
            />
          </div>

          {images.length > 1 && (
            <div className="flex space-x-3 overflow-x-auto pb-2">
              {images.map((img, idx) => (
                <button
                  key={idx}
                  onClick={() => setSelectedImage(idx)}
                  className={`w-20 h-20 rounded-2xl bg-white border-2 p-2 shrink-0 transition overflow-hidden ${
                    selectedImage === idx ? 'border-brand-500 shadow-md' : 'border-slate-200 hover:border-slate-300'
                  }`}
                >
                  <img src={img} alt="" className="object-contain w-full h-full" />
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Right: Product Details & Purchase Form */}
        <div className="space-y-6">
          <div>
            <span className="text-xs font-extrabold uppercase tracking-widest text-brand-600">{brand}</span>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight mt-1 leading-snug">
              {title}
            </h1>
            <div className="mt-3 flex items-center space-x-4">
              <RatingStars rating={average_rating} size="md" reviewCount={review_count} />
              <span className="text-slate-300">|</span>
              {in_stock ? (
                <span className="text-xs font-bold text-emerald-600 flex items-center">
                  <Check className="w-4 h-4 mr-1" /> In Stock ({stock} available)
                </span>
              ) : (
                <span className="text-xs font-bold text-rose-500">Currently Out of Stock</span>
              )}
            </div>
          </div>

          {/* Pricing Card */}
          <div className="bg-slate-50 border border-slate-200/80 rounded-2xl p-5 flex items-baseline space-x-3">
            <span className="text-3xl font-extrabold text-slate-900">
              ₹{Number(final_price || price).toLocaleString('en-IN')}
            </span>
            {discount_percent > 0 && (
              <>
                <span className="text-base text-slate-400 line-through">
                  ₹{Number(price).toLocaleString('en-IN')}
                </span>
                <span className="bg-rose-500 text-white text-xs font-bold px-2 py-0.5 rounded-full">
                  {discount_percent}% OFF
                </span>
              </>
            )}
          </div>

          {/* Description */}
          <p className="text-sm text-slate-600 leading-relaxed">
            {description}
          </p>

          {/* Quantity & CTA */}
          <div className="space-y-4 pt-4 border-t border-slate-100">
            <div className="flex items-center space-x-4">
              <label className="text-xs font-bold text-slate-700">Quantity:</label>
              <div className="flex items-center border border-slate-200 rounded-xl bg-white">
                <button
                  disabled={quantity <= 1 || !in_stock}
                  onClick={() => setQuantity((q) => Math.max(1, q - 1))}
                  className="px-3 py-1.5 text-sm font-bold text-slate-600 hover:bg-slate-50 disabled:opacity-30 rounded-l-xl"
                >
                  -
                </button>
                <span className="px-4 py-1.5 text-xs font-extrabold text-slate-900">{quantity}</span>
                <button
                  disabled={quantity >= stock || !in_stock}
                  onClick={() => setQuantity((q) => Math.min(stock, q + 1))}
                  className="px-3 py-1.5 text-sm font-bold text-slate-600 hover:bg-slate-50 disabled:opacity-30 rounded-r-xl"
                >
                  +
                </button>
              </div>
            </div>

            <div className="flex gap-4">
              <button
                onClick={() => onAddToCart && onAddToCart(product, quantity)}
                disabled={!in_stock}
                className="flex-1 bg-brand-600 hover:bg-brand-500 text-white font-bold text-sm py-3.5 px-6 rounded-2xl shadow-lg shadow-brand-500/25 transition disabled:opacity-40 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
              >
                <ShoppingCart className="w-4 h-4" />
                <span>{in_stock ? 'Add to Shopping Cart' : 'Out of Stock'}</span>
              </button>
            </div>
          </div>

          {/* Trust Guarantees */}
          <div className="grid grid-cols-2 gap-4 pt-4 border-t border-slate-100 text-xs text-slate-500">
            <div className="flex items-center space-x-2">
              <ShieldCheck className="w-5 h-5 text-emerald-600" />
              <span>1 Year Manufacturer Warranty</span>
            </div>
            <div className="flex items-center space-x-2">
              <Truck className="w-5 h-5 text-brand-600" />
              <span>Fast Tracked Dispatch</span>
            </div>
          </div>
        </div>
      </div>

      {/* Specifications Table */}
      {specifications && Object.keys(specifications).length > 0 && (
        <div className="bg-white rounded-3xl border border-slate-200/80 p-8 shadow-sm">
          <h3 className="text-lg font-bold text-slate-900 mb-6">Technical Specifications</h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {Object.entries(specifications).map(([key, val]) => (
              <div key={key} className="flex justify-between py-2.5 px-4 bg-slate-50 rounded-xl text-xs">
                <span className="font-semibold text-slate-500 capitalize">{key.replace('_', ' ')}</span>
                <span className="font-bold text-slate-900">{String(val)}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Customer Reviews Section */}
      <div className="bg-white rounded-3xl border border-slate-200/80 p-8 shadow-sm space-y-8">
        <div className="flex items-center justify-between pb-6 border-b border-slate-100">
          <div>
            <h3 className="text-lg font-bold text-slate-900">Customer Ratings & Reviews</h3>
            <p className="text-xs text-slate-500 mt-0.5">Real verified buyer feedback</p>
          </div>
          <div className="flex items-center space-x-2">
            <RatingStars rating={average_rating} size="lg" reviewCount={review_count} />
          </div>
        </div>

        {/* Submit Review Form */}
        {isAuthenticated ? (
          <form onSubmit={handleReviewSubmit} className="bg-slate-50 p-6 rounded-2xl border border-slate-200 space-y-4">
            <h4 className="text-sm font-bold text-slate-800">Leave a Review</h4>

            {reviewFeedback.error && (
              <div className="p-3 bg-rose-50 text-rose-700 text-xs rounded-xl">{reviewFeedback.error}</div>
            )}
            {reviewFeedback.success && (
              <div className="p-3 bg-emerald-50 text-emerald-700 text-xs rounded-xl">{reviewFeedback.success}</div>
            )}

            <div className="flex items-center space-x-3">
              <label className="text-xs font-semibold text-slate-600">Rating:</label>
              <div className="flex space-x-1">
                {[1, 2, 3, 4, 5].map((star) => (
                  <button
                    key={star}
                    type="button"
                    onClick={() => setReviewRating(star)}
                    className="p-1 text-amber-400 hover:scale-110 transition"
                  >
                    <Star className={`w-5 h-5 ${star <= reviewRating ? 'fill-amber-400' : 'text-slate-300'}`} />
                  </button>
                ))}
              </div>
            </div>

            <textarea
              rows="3"
              placeholder="Share your experience with this electronic device..."
              value={reviewComment}
              onChange={(e) => setReviewComment(e.target.value)}
              required
              className="w-full bg-white border border-slate-200 text-xs rounded-xl p-3 focus:outline-none focus:border-brand-500"
            ></textarea>

            <button
              type="submit"
              disabled={submittingReview}
              className="bg-slate-900 text-white text-xs font-bold px-5 py-2.5 rounded-full hover:bg-brand-600 transition disabled:opacity-40"
            >
              {submittingReview ? 'Submitting...' : 'Post Review'}
            </button>
          </form>
        ) : (
          <div className="p-4 bg-slate-50 rounded-2xl text-center text-xs text-slate-500">
            Please <Link to="/login" className="text-brand-600 font-bold underline">log in</Link> to share a product review.
          </div>
        )}

        {/* Reviews List */}
        <div className="space-y-4">
          {reviews.length > 0 ? (
            reviews.map((rev) => (
              <div key={rev.id} className="p-4 bg-slate-50/60 rounded-2xl border border-slate-100 space-y-1.5">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-slate-900">{rev.user_name}</span>
                  <RatingStars rating={rev.rating} showNumber={false} />
                </div>
                <p className="text-xs text-slate-600 leading-relaxed">{rev.comment}</p>
                <span className="text-[10px] text-slate-400 block">
                  {rev.created_at ? new Date(rev.created_at).toLocaleDateString() : 'Verified Buyer'}
                </span>
              </div>
            ))
          ) : (
            <p className="text-xs text-slate-400 text-center py-4">No reviews yet. Be the first to review this product!</p>
          )}
        </div>
      </div>

      {/* AI Recommendations & Similar Products */}
      {similarProducts && similarProducts.length > 0 && (
        <div className="mt-12 bg-white rounded-3xl p-8 border border-slate-100 shadow-sm space-y-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="p-2 rounded-xl bg-purple-50 text-purple-600">
                <Sparkles className="w-5 h-5 text-purple-600 fill-purple-600" />
              </div>
              <div>
                <h3 className="text-lg font-bold text-slate-900">AI Recommended Alternatives</h3>
                <p className="text-xs text-slate-500">
                  Smart suggestions dynamically matched by category, brand affinity, and price range.
                </p>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {similarProducts.map((sim) => (
              <Link
                key={sim.id}
                to={`/product/${sim.id}`}
                className="group bg-slate-50/70 hover:bg-white rounded-2xl p-4 border border-slate-200/80 hover:border-purple-300 hover:shadow-md transition-all flex flex-col justify-between"
              >
                <div>
                  <div className="aspect-square w-full rounded-xl overflow-hidden bg-white mb-3 border border-slate-100">
                    <img
                      src={sim.image || 'https://images.unsplash.com/photo-1526738549149-8e07eca6c147'}
                      alt={sim.title}
                      className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                    />
                  </div>
                  <span className="text-[10px] font-bold uppercase tracking-wider text-purple-600">
                    {sim.brand}
                  </span>
                  <h4 className="font-bold text-xs text-slate-900 group-hover:text-purple-700 transition-colors line-clamp-2 mt-0.5">
                    {sim.title}
                  </h4>
                </div>

                <div className="mt-3 pt-2 border-t border-slate-200/50 flex items-center justify-between">
                  <div className="font-extrabold text-xs text-slate-900">
                    ₹{sim.final_price?.toLocaleString('en-IN')}
                  </div>
                  {sim.average_rating > 0 && (
                    <div className="flex items-center text-[11px] font-bold text-amber-500">
                      ★ {sim.average_rating}
                    </div>
                  )}
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
