import React, { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { productService } from '../../services/productService';
import { orderService } from '../../services/orderService';
import ProductModal from './ProductModal';
import {
  Package,
  ShoppingBag,
  DollarSign,
  AlertTriangle,
  Plus,
  Edit,
  Trash2,
  Clock,
  CheckCircle,
  Truck,
  Search,
  Filter,
  Check,
  RefreshCw,
  ExternalLink,
} from 'lucide-react';
import { Link } from 'react-router-dom';

export default function SellerDashboard() {
  const { user } = useAuth();
  const [activeTab, setActiveTab] = useState('products'); // 'products' | 'orders'

  // Dynamic Metrics State
  const [productStats, setProductStats] = useState({
    total_products: 0,
    total_stock: 0,
    low_stock: 0,
    out_of_stock: 0,
  });
  const [orderStats, setOrderStats] = useState({
    total_revenue: 0,
    total_orders: 0,
    items_sold: 0,
    pending_fulfillment: 0,
    completed_orders: 0,
  });

  // Products Tab State
  const [products, setProducts] = useState([]);
  const [productsLoading, setProductsLoading] = useState(true);
  const [productSearch, setProductSearch] = useState('');
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [selectedProduct, setSelectedProduct] = useState(null);
  const [deletingId, setDeletingId] = useState(null);

  // Orders Tab State
  const [orders, setOrders] = useState([]);
  const [ordersLoading, setOrdersLoading] = useState(true);
  const [updatingOrderId, setUpdatingOrderId] = useState(null);
  const [statusMessage, setStatusMessage] = useState({ type: '', text: '' });

  // 1. Load Seller Analytics
  const fetchStats = async () => {
    try {
      const [pStats, oStats] = await Promise.all([
        productService.getSellerStats().catch(() => null),
        orderService.getSellerStats().catch(() => null),
      ]);
      if (pStats) setProductStats(pStats);
      if (oStats) setOrderStats(oStats);
    } catch (err) {
      console.error('Error fetching seller stats', err);
    }
  };

  // 2. Load Seller Products
  const fetchProducts = async () => {
    setProductsLoading(true);
    try {
      const res = await productService.getSellerProducts(1, 100);
      setProducts(res.products || []);
    } catch (err) {
      console.error('Failed to load products', err);
    } finally {
      setProductsLoading(false);
    }
  };

  // 3. Load Seller Orders
  const fetchOrders = async () => {
    setOrdersLoading(true);
    try {
      const res = await orderService.getSellerOrders(1, 50);
      setOrders(res.orders || []);
    } catch (err) {
      console.error('Failed to load seller orders', err);
    } finally {
      setOrdersLoading(false);
    }
  };

  useEffect(() => {
    fetchStats();
    fetchProducts();
    fetchOrders();
  }, []);

  // Handle Product Actions
  const handleOpenCreateModal = () => {
    setSelectedProduct(null);
    setIsModalOpen(true);
  };

  const handleOpenEditModal = (prod) => {
    setSelectedProduct(prod);
    setIsModalOpen(true);
  };

  const handleDeleteProduct = async (productId, title) => {
    if (!window.confirm(`Are you sure you want to permanently delete "${title}"?`)) {
      return;
    }
    setDeletingId(productId);
    try {
      await productService.deleteProduct(productId);
      setStatusMessage({ type: 'success', text: `Product "${title}" deleted.` });
      fetchProducts();
      fetchStats();
    } catch (err) {
      setStatusMessage({
        type: 'error',
        text: err.response?.data?.detail || 'Failed to delete product.',
      });
    } finally {
      setDeletingId(null);
    }
  };

  // Handle Order Status Transition by Seller
  const handleUpdateOrderStatus = async (orderId, newStatus) => {
    setUpdatingOrderId(orderId);
    try {
      await orderService.updateOrderStatus(orderId, newStatus, `Updated to ${newStatus} by seller.`);
      setStatusMessage({
        type: 'success',
        text: `Order status successfully transitioned to "${newStatus}".`,
      });
      fetchOrders();
      fetchStats();
    } catch (err) {
      setStatusMessage({
        type: 'error',
        text: err.response?.data?.detail || 'Failed to update order status.',
      });
    } finally {
      setUpdatingOrderId(null);
    }
  };

  // Filtered products list
  const filteredProducts = products.filter((p) => {
    const q = productSearch.toLowerCase();
    return (
      p.title.toLowerCase().includes(q) ||
      p.brand.toLowerCase().includes(q) ||
      p.category_id.toLowerCase().includes(q)
    );
  });

  const isApproved = user?.is_approved ?? false;
  const sellerStatus = user?.seller_profile?.status || (isApproved ? 'approved' : 'pending');

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-6">
        {/* Verification Status Banner */}
        {sellerStatus === 'pending' && (
          <div className="bg-amber-50 border-l-4 border-amber-500 p-4 rounded-xl shadow-sm flex items-start gap-3">
            <AlertTriangle className="w-5 h-5 text-amber-600 mt-0.5 shrink-0" />
            <div>
              <h4 className="text-sm font-semibold text-amber-800">
                Seller Account Pending Verification
              </h4>
              <p className="text-xs text-amber-700 mt-1">
                Your merchant registration is under administrative verification. You can stage your
                products and configure pricing; listings will be published across Nexora immediately
                upon approval.
              </p>
            </div>
          </div>
        )}

        {sellerStatus === 'suspended' && (
          <div className="bg-red-50 border-l-4 border-red-500 p-4 rounded-xl shadow-sm flex items-start gap-3">
            <AlertTriangle className="w-5 h-5 text-red-600 mt-0.5 shrink-0" />
            <div>
              <h4 className="text-sm font-semibold text-red-800">
                Seller Account Suspended
              </h4>
              <p className="text-xs text-red-700 mt-1">
                Your store has been temporarily paused by admin moderation. Please contact support.
              </p>
            </div>
          </div>
        )}

        {/* Dashboard Header */}
        <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2">
              <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-indigo-50 text-indigo-700 uppercase tracking-wide">
                Merchant Hub
              </span>
              <span
                className={`text-xs font-medium px-2 py-0.5 rounded-full capitalize ${
                  isApproved
                    ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                    : 'bg-amber-50 text-amber-700 border border-amber-200'
                }`}
              >
                {sellerStatus}
              </span>
            </div>
            <h1 className="text-2xl font-black text-gray-900 mt-1">
              {user?.seller_profile?.business_name || user?.name}'s Dashboard
            </h1>
            <p className="text-sm text-gray-500 mt-0.5">
              Manage your electronics inventory, update stock in real-time, and fulfill customer orders.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={() => {
                fetchStats();
                fetchProducts();
                fetchOrders();
              }}
              className="p-2.5 border border-gray-200 text-gray-600 hover:text-indigo-600 hover:border-indigo-300 rounded-xl transition-colors"
              title="Refresh Data"
            >
              <RefreshCw className="w-4 h-4" />
            </button>
            <button
              onClick={handleOpenCreateModal}
              className="px-5 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-sm font-semibold shadow-md shadow-indigo-100 transition-colors flex items-center gap-2"
            >
              <Plus className="w-4 h-4" /> Add Product
            </button>
          </div>
        </div>

        {/* Alert Notifications */}
        {statusMessage.text && (
          <div
            className={`p-4 rounded-xl text-sm flex items-center justify-between shadow-sm ${
              statusMessage.type === 'success'
                ? 'bg-emerald-50 text-emerald-800 border border-emerald-200'
                : 'bg-red-50 text-red-800 border border-red-200'
            }`}
          >
            <span>{statusMessage.text}</span>
            <button
              onClick={() => setStatusMessage({ type: '', text: '' })}
              className="text-xs font-bold uppercase underline ml-4"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* Real-Time Dynamic Metrics Overview Cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm flex items-center gap-4">
            <div className="p-3 bg-indigo-50 text-indigo-600 rounded-xl">
              <Package className="w-6 h-6" />
            </div>
            <div>
              <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider">
                Listed Products
              </p>
              <h3 className="text-2xl font-black text-gray-900 mt-0.5">
                {productStats.total_products}
              </h3>
              <p className="text-xs text-gray-500 mt-0.5">
                Units in stock: {productStats.total_stock}
              </p>
            </div>
          </div>

          <div className="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm flex items-center gap-4">
            <div className="p-3 bg-emerald-50 text-emerald-600 rounded-xl">
              <DollarSign className="w-6 h-6" />
            </div>
            <div>
              <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider">
                Gross Earnings
              </p>
              <h3 className="text-2xl font-black text-gray-900 mt-0.5">
                ₹{orderStats.total_revenue.toLocaleString('en-IN')}
              </h3>
              <p className="text-xs text-gray-500 mt-0.5">
                {orderStats.items_sold} electronics sold
              </p>
            </div>
          </div>

          <div className="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm flex items-center gap-4">
            <div className="p-3 bg-blue-50 text-blue-600 rounded-xl">
              <ShoppingBag className="w-6 h-6" />
            </div>
            <div>
              <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider">
                Orders Received
              </p>
              <h3 className="text-2xl font-black text-gray-900 mt-0.5">
                {orderStats.total_orders}
              </h3>
              <p className="text-xs text-blue-600 font-medium mt-0.5">
                {orderStats.pending_fulfillment} pending dispatch
              </p>
            </div>
          </div>

          <div className="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm flex items-center gap-4">
            <div
              className={`p-3 rounded-xl ${
                productStats.low_stock > 0 || productStats.out_of_stock > 0
                  ? 'bg-amber-50 text-amber-600'
                  : 'bg-gray-50 text-gray-400'
              }`}
            >
              <AlertTriangle className="w-6 h-6" />
            </div>
            <div>
              <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider">
                Low / Out Stock
              </p>
              <h3 className="text-2xl font-black text-gray-900 mt-0.5">
                {productStats.low_stock + productStats.out_of_stock}
              </h3>
              <p className="text-xs text-amber-600 mt-0.5">
                {productStats.out_of_stock} out of stock
              </p>
            </div>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="flex border-b border-gray-200 gap-8">
          <button
            onClick={() => setActiveTab('products')}
            className={`pb-3 text-sm font-bold flex items-center gap-2 border-b-2 transition-colors ${
              activeTab === 'products'
                ? 'border-indigo-600 text-indigo-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
          >
            <Package className="w-4 h-4" /> My Products ({products.length})
          </button>
          <button
            onClick={() => setActiveTab('orders')}
            className={`pb-3 text-sm font-bold flex items-center gap-2 border-b-2 transition-colors ${
              activeTab === 'orders'
                ? 'border-indigo-600 text-indigo-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
          >
            <ShoppingBag className="w-4 h-4" /> Fulfillment & Orders ({orders.length})
          </button>
        </div>

        {/* TAB 1: PRODUCTS & INVENTORY */}
        {activeTab === 'products' && (
          <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
            {/* Table Toolbar */}
            <div className="p-4 border-b border-gray-100 flex flex-col sm:flex-row items-center justify-between gap-3">
              <div className="relative w-full sm:w-72">
                <Search className="w-4 h-4 text-gray-400 absolute left-3 top-3" />
                <input
                  type="text"
                  placeholder="Search title, brand, category..."
                  value={productSearch}
                  onChange={(e) => setProductSearch(e.target.value)}
                  className="w-full pl-9 pr-4 py-2 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-indigo-500 outline-none"
                />
              </div>

              <div className="text-xs text-gray-500">
                Showing {filteredProducts.length} of {products.length} listed products
              </div>
            </div>

            {/* Products Table */}
            {productsLoading ? (
              <div className="p-12 text-center text-gray-400">
                <div className="w-8 h-8 border-4 border-indigo-600 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
                Loading inventory...
              </div>
            ) : filteredProducts.length === 0 ? (
              <div className="p-12 text-center">
                <Package className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                <h3 className="text-base font-bold text-gray-700">No products found</h3>
                <p className="text-xs text-gray-400 max-w-sm mx-auto mt-1 mb-4">
                  {productSearch
                    ? 'No products matched your search keyword.'
                    : 'You have not listed any electronic products in your catalog yet.'}
                </p>
                {!productSearch && (
                  <button
                    onClick={handleOpenCreateModal}
                    className="px-4 py-2 bg-indigo-600 text-white rounded-xl text-xs font-semibold"
                  >
                    Add Your First Product
                  </button>
                )}
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm text-gray-600">
                  <thead className="bg-gray-50/70 text-xs uppercase font-semibold text-gray-500 border-b border-gray-100">
                    <tr>
                      <th className="px-6 py-3.5">Product</th>
                      <th className="px-4 py-3.5">Category</th>
                      <th className="px-4 py-3.5">Price</th>
                      <th className="px-4 py-3.5">Stock</th>
                      <th className="px-4 py-3.5">Status</th>
                      <th className="px-6 py-3.5 text-right">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-100">
                    {filteredProducts.map((p) => {
                      const isLowStock = p.stock > 0 && p.stock <= 5;
                      const isOutOfStock = p.stock === 0;

                      return (
                        <tr key={p.id} className="hover:bg-gray-50/50 transition-colors">
                          <td className="px-6 py-4">
                            <div className="flex items-center gap-3">
                              <img
                                src={
                                  p.images && p.images[0]
                                    ? p.images[0]
                                    : 'https://images.unsplash.com/photo-1526738549149-8e07eca6c147'
                                }
                                alt={p.title}
                                className="w-12 h-12 rounded-lg object-cover border border-gray-100 bg-gray-50 shrink-0"
                              />
                              <div>
                                <Link
                                  to={`/product/${p.id}`}
                                  className="font-bold text-gray-900 hover:text-indigo-600 transition-colors line-clamp-1"
                                >
                                  {p.title}
                                </Link>
                                <span className="text-xs text-gray-400 uppercase font-semibold tracking-wider">
                                  {p.brand}
                                </span>
                              </div>
                            </div>
                          </td>

                          <td className="px-4 py-4 capitalize font-medium text-gray-700">
                            {p.category_id}
                          </td>

                          <td className="px-4 py-4">
                            <div className="font-bold text-gray-900">
                              ₹{p.final_price?.toLocaleString('en-IN')}
                            </div>
                            {p.discount_percent > 0 && (
                              <div className="text-xs text-gray-400 line-through">
                                ₹{p.price?.toLocaleString('en-IN')} ({p.discount_percent}% off)
                              </div>
                            )}
                          </td>

                          <td className="px-4 py-4">
                            <span
                              className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold ${
                                isOutOfStock
                                  ? 'bg-red-50 text-red-700 border border-red-200'
                                  : isLowStock
                                  ? 'bg-amber-50 text-amber-700 border border-amber-200'
                                  : 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                              }`}
                            >
                              {p.stock} units
                            </span>
                          </td>

                          <td className="px-4 py-4">
                            <span
                              className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${
                                p.is_active
                                  ? 'bg-emerald-50 text-emerald-700'
                                  : 'bg-gray-100 text-gray-500'
                              }`}
                            >
                              {p.is_active ? 'Active' : 'Draft'}
                            </span>
                          </td>

                          <td className="px-6 py-4 text-right">
                            <div className="flex items-center justify-end gap-2">
                              <Link
                                to={`/product/${p.id}`}
                                className="p-1.5 text-gray-400 hover:text-indigo-600 rounded-lg hover:bg-gray-100"
                                title="View in Catalog"
                              >
                                <ExternalLink className="w-4 h-4" />
                              </Link>
                              <button
                                onClick={() => handleOpenEditModal(p)}
                                className="p-1.5 text-gray-400 hover:text-indigo-600 rounded-lg hover:bg-gray-100"
                                title="Edit Product"
                              >
                                <Edit className="w-4 h-4" />
                              </button>
                              <button
                                onClick={() => handleDeleteProduct(p.id, p.title)}
                                disabled={deletingId === p.id}
                                className="p-1.5 text-gray-400 hover:text-red-600 rounded-lg hover:bg-red-50"
                                title="Delete Product"
                              >
                                {deletingId === p.id ? (
                                  <div className="w-4 h-4 border-2 border-red-500 border-t-transparent rounded-full animate-spin"></div>
                                ) : (
                                  <Trash2 className="w-4 h-4" />
                                )}
                              </button>
                            </div>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}

        {/* TAB 2: FULFILLMENT & ORDERS */}
        {activeTab === 'orders' && (
          <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
            {ordersLoading ? (
              <div className="p-12 text-center text-gray-400">
                <div className="w-8 h-8 border-4 border-indigo-600 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
                Loading customer orders...
              </div>
            ) : orders.length === 0 ? (
              <div className="p-12 text-center">
                <ShoppingBag className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                <h3 className="text-base font-bold text-gray-700">No customer orders yet</h3>
                <p className="text-xs text-gray-400 max-w-sm mx-auto mt-1">
                  When customers purchase your listed electronics, the orders will appear here for
                  packaging and shipping.
                </p>
              </div>
            ) : (
              <div className="divide-y divide-gray-100">
                {orders.map((order) => {
                  const isUpdating = updatingOrderId === order.id;

                  // Filter items that belong to this seller
                  const sellerItems = order.items.filter(
                    (it) => it.seller_id === user?.id || user?.role === 'admin'
                  );
                  const sellerSubtotal = sellerItems.reduce(
                    (acc, it) => acc + (it.subtotal || it.price * it.quantity),
                    0
                  );

                  return (
                    <div key={order.id} className="p-6 hover:bg-gray-50/50 transition-colors">
                      {/* Order Header */}
                      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-4">
                        <div>
                          <div className="flex items-center gap-2">
                            <span className="font-black text-gray-900 font-mono text-base">
                              {order.order_number}
                            </span>
                            <span
                              className={`text-xs font-semibold px-2.5 py-0.5 rounded-full capitalize ${
                                order.order_status === 'delivered'
                                  ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                                  : order.order_status === 'shipped'
                                  ? 'bg-blue-50 text-blue-700 border border-blue-200'
                                  : order.order_status === 'cancelled'
                                  ? 'bg-red-50 text-red-700 border border-red-200'
                                  : 'bg-amber-50 text-amber-700 border border-amber-200'
                              }`}
                            >
                              {order.order_status}
                            </span>
                          </div>
                          <p className="text-xs text-gray-400 mt-1">
                            Placed on {new Date(order.created_at).toLocaleString()} • Customer:{' '}
                            <span className="font-semibold text-gray-700">{order.user_name}</span>
                          </p>
                        </div>

                        {/* Status Transition Action by Seller */}
                        <div className="flex items-center gap-2">
                          <label className="text-xs font-semibold text-gray-500 uppercase">
                            Update Status:
                          </label>
                          <select
                            value={order.order_status}
                            disabled={isUpdating || order.order_status === 'delivered' || order.order_status === 'cancelled'}
                            onChange={(e) => handleUpdateOrderStatus(order.id, e.target.value)}
                            className="text-xs font-semibold px-3 py-1.5 border border-gray-300 rounded-lg bg-white outline-none focus:ring-2 focus:ring-indigo-500 disabled:opacity-50"
                          >
                            <option value="pending">Pending</option>
                            <option value="processing">Processing (Packaging)</option>
                            <option value="shipped">Shipped (In Transit)</option>
                            <option value="delivered">Delivered</option>
                          </select>
                          {isUpdating && (
                            <div className="w-4 h-4 border-2 border-indigo-600 border-t-transparent rounded-full animate-spin"></div>
                          )}
                        </div>
                      </div>

                      {/* Items Ordered from this Seller */}
                      <div className="bg-gray-50/70 p-4 rounded-xl border border-gray-100 space-y-2">
                        <div className="text-xs font-semibold uppercase tracking-wider text-gray-400 mb-2">
                          Items to Fulfill ({sellerItems.length}):
                        </div>
                        {sellerItems.map((item, idx) => (
                          <div key={idx} className="flex items-center justify-between text-sm">
                            <div className="flex items-center gap-3">
                              <img
                                src={
                                  item.image ||
                                  'https://images.unsplash.com/photo-1526738549149-8e07eca6c147'
                                }
                                alt={item.title}
                                className="w-10 h-10 rounded-lg object-cover border border-gray-200 bg-white"
                              />
                              <div>
                                <p className="font-medium text-gray-900">{item.title}</p>
                                <p className="text-xs text-gray-400">
                                  Qty: {item.quantity} × ₹{item.price?.toLocaleString('en-IN')}
                                </p>
                              </div>
                            </div>
                            <div className="font-bold text-gray-900">
                              ₹{(item.subtotal || item.price * item.quantity)?.toLocaleString('en-IN')}
                            </div>
                          </div>
                        ))}
                      </div>

                      {/* Delivery Address & Seller Total */}
                      <div className="flex flex-col sm:flex-row sm:items-center justify-between pt-3 text-xs text-gray-500 gap-2">
                        <div>
                          <span className="font-semibold text-gray-700">Ship to: </span>
                          {order.shipping_address?.full_name}, {order.shipping_address?.street_address},{' '}
                          {order.shipping_address?.city}, {order.shipping_address?.state} -{' '}
                          {order.shipping_address?.postal_code} (Ph: {order.shipping_address?.phone})
                        </div>
                        <div className="font-bold text-sm text-gray-900">
                          Your Item Payout: ₹{sellerSubtotal.toLocaleString('en-IN')}
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        )}
      </div>

      {/* Modal for Add / Edit Product */}
      <ProductModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        onSaved={() => {
          fetchProducts();
          fetchStats();
          setStatusMessage({
            type: 'success',
            text: selectedProduct
              ? 'Product updated successfully.'
              : 'New product listed in catalog!',
          });
        }}
        productToEdit={selectedProduct}
      />
    </div>
  );
}
