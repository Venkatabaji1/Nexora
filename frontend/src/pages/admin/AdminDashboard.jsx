import React, { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { authService } from '../../services/authService';
import { productService } from '../../services/productService';
import { orderService } from '../../services/orderService';
import CategoryModal from './CategoryModal';
import {
  Users,
  Store,
  Layers,
  ShoppingBag,
  DollarSign,
  Package,
  CheckCircle,
  XCircle,
  AlertTriangle,
  RefreshCw,
  Plus,
  Edit,
  Trash2,
  Search,
  Clock,
  ShieldCheck,
  Eye,
} from 'lucide-react';
import { Link } from 'react-router-dom';

export default function AdminDashboard() {
  const { user } = useAuth();
  const [activeTab, setActiveTab] = useState('sellers'); // 'sellers' | 'categories' | 'customers' | 'orders'

  // Dynamic Metrics State
  const [userStats, setUserStats] = useState({
    total_customers: 0,
    total_sellers: 0,
    pending_sellers: 0,
    approved_sellers: 0,
    suspended_sellers: 0,
  });
  const [catalogStats, setCatalogStats] = useState({
    total_products: 0,
    active_products: 0,
    out_of_stock: 0,
    total_inventory_units: 0,
  });
  const [orderStats, setOrderStats] = useState({
    gross_revenue: 0,
    total_orders: 0,
    status_breakdown: {},
  });

  // Tab 1: Sellers
  const [sellers, setSellers] = useState([]);
  const [sellerStatusFilter, setSellerStatusFilter] = useState('');
  const [sellersLoading, setSellersLoading] = useState(true);
  const [updatingSellerId, setUpdatingSellerId] = useState(null);

  // Tab 2: Categories
  const [categories, setCategories] = useState([]);
  const [categoriesLoading, setCategoriesLoading] = useState(true);
  const [isCategoryModalOpen, setIsCategoryModalOpen] = useState(false);
  const [selectedCategory, setSelectedCategory] = useState(null);

  // Tab 3: Customers
  const [customers, setCustomers] = useState([]);
  const [customersLoading, setCustomersLoading] = useState(true);
  const [customerSearch, setCustomerSearch] = useState('');

  // Tab 4: Orders
  const [orders, setOrders] = useState([]);
  const [orderStatusFilter, setOrderStatusFilter] = useState('');
  const [ordersLoading, setOrdersLoading] = useState(true);
  const [updatingOrderId, setUpdatingOrderId] = useState(null);

  // Feedback Notification
  const [notification, setNotification] = useState({ type: '', text: '' });

  // 1. Fetch Dynamic Platform Statistics
  const fetchAllStats = async () => {
    try {
      const [uStats, cStats, oStats] = await Promise.all([
        authService.getUserStats().catch(() => null),
        productService.getAdminCatalogStats().catch(() => null),
        orderService.getAdminStats().catch(() => null),
      ]);
      if (uStats?.data) setUserStats(uStats.data);
      if (cStats) setCatalogStats(cStats);
      if (oStats) setOrderStats(oStats);
    } catch (err) {
      console.error('Error fetching admin statistics', err);
    }
  };

  // 2. Fetch Sellers
  const fetchSellers = async () => {
    setSellersLoading(true);
    try {
      const res = await authService.getSellers(sellerStatusFilter || null);
      setSellers(res?.data?.sellers || []);
    } catch (err) {
      console.error('Failed to fetch sellers', err);
    } finally {
      setSellersLoading(false);
    }
  };

  // 3. Fetch Categories
  const fetchCategories = async () => {
    setCategoriesLoading(true);
    try {
      const cats = await productService.getCategories();
      setCategories(cats || []);
    } catch (err) {
      console.error('Failed to fetch categories', err);
    } finally {
      setCategoriesLoading(false);
    }
  };

  // 4. Fetch Customers
  const fetchCustomers = async () => {
    setCustomersLoading(true);
    try {
      const res = await authService.getCustomers();
      setCustomers(res?.data?.customers || []);
    } catch (err) {
      console.error('Failed to fetch customers', err);
    } finally {
      setCustomersLoading(false);
    }
  };

  // 5. Fetch Global Orders
  const fetchOrders = async () => {
    setOrdersLoading(true);
    try {
      const res = await orderService.getAdminOrders(orderStatusFilter || null);
      setOrders(res?.orders || []);
    } catch (err) {
      console.error('Failed to fetch global orders', err);
    } finally {
      setOrdersLoading(false);
    }
  };

  useEffect(() => {
    fetchAllStats();
    fetchSellers();
    fetchCategories();
    fetchCustomers();
    fetchOrders();
  }, []);

  useEffect(() => {
    fetchSellers();
  }, [sellerStatusFilter]);

  useEffect(() => {
    fetchOrders();
  }, [orderStatusFilter]);

  // Handle Seller Status Moderation (Approve, Reject, Suspend)
  const handleModerateSeller = async (sellerId, newStatus, sellerName) => {
    const notes = prompt(`Enter moderation reason or notes for ${sellerName}:`, `Status updated to ${newStatus}`);
    if (notes === null) return; // User cancelled prompt

    setUpdatingSellerId(sellerId);
    try {
      await authService.updateSellerStatus(sellerId, newStatus, notes);
      setNotification({
        type: 'success',
        text: `Seller "${sellerName}" status updated to ${newStatus.toUpperCase()}.`,
      });
      fetchSellers();
      fetchAllStats();
    } catch (err) {
      setNotification({
        type: 'error',
        text: err.response?.data?.message || 'Failed to update seller status.',
      });
    } finally {
      setUpdatingSellerId(null);
    }
  };

  // Handle Category Delete
  const handleDeleteCategory = async (catId, catName) => {
    if (!window.confirm(`Delete category "${catName}"? This cannot be undone.`)) return;

    try {
      await productService.deleteCategory(catId);
      setNotification({ type: 'success', text: `Category "${catName}" deleted.` });
      fetchCategories();
    } catch (err) {
      setNotification({
        type: 'error',
        text: err.response?.data?.detail || 'Failed to delete category.',
      });
    }
  };

  // Handle Order Status Override by Admin
  const handleUpdateOrderStatus = async (orderId, newStatus) => {
    setUpdatingOrderId(orderId);
    try {
      await orderService.updateOrderStatus(orderId, newStatus, `Status updated to ${newStatus} by platform SuperAdmin.`);
      setNotification({
        type: 'success',
        text: `Order status updated to ${newStatus}.`,
      });
      fetchOrders();
      fetchAllStats();
    } catch (err) {
      setNotification({
        type: 'error',
        text: err.response?.data?.detail || 'Failed to update order status.',
      });
    } finally {
      setUpdatingOrderId(null);
    }
  };

  // Filtered customer list
  const filteredCustomers = customers.filter((c) => {
    const q = customerSearch.toLowerCase();
    return c.name.toLowerCase().includes(q) || c.email.toLowerCase().includes(q);
  });

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-6">
        {/* Admin Portal Header */}
        <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="p-3 bg-indigo-600 text-white rounded-2xl shadow-md shadow-indigo-100">
              <ShieldCheck className="w-7 h-7" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-2xl font-black text-gray-900">Nexora Admin Portal</h1>
                <span className="text-xs font-bold px-2 py-0.5 rounded-full bg-indigo-100 text-indigo-800 uppercase tracking-wide">
                  SuperAdmin
                </span>
              </div>
              <p className="text-sm text-gray-500 mt-0.5">
                Centralized platform governance, seller approvals, category taxonomy, and transaction oversight.
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={() => {
                fetchAllStats();
                fetchSellers();
                fetchCategories();
                fetchCustomers();
                fetchOrders();
              }}
              className="p-2.5 border border-gray-200 text-gray-600 hover:text-indigo-600 hover:border-indigo-300 rounded-xl transition-colors"
              title="Refresh All Dynamic Data"
            >
              <RefreshCw className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Feedback Alert */}
        {notification.text && (
          <div
            className={`p-4 rounded-xl text-sm flex items-center justify-between shadow-sm ${
              notification.type === 'success'
                ? 'bg-emerald-50 text-emerald-800 border border-emerald-200'
                : 'bg-red-50 text-red-800 border border-red-200'
            }`}
          >
            <span>{notification.text}</span>
            <button
              onClick={() => setNotification({ type: '', text: '' })}
              className="text-xs font-bold uppercase underline ml-4"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* Global Real-time Metrics Grid */}
        <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
          <div className="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm flex items-center gap-4">
            <div className="p-3 bg-emerald-50 text-emerald-600 rounded-xl">
              <DollarSign className="w-6 h-6" />
            </div>
            <div>
              <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider">
                Gross Revenue
              </p>
              <h3 className="text-xl font-black text-gray-900 mt-0.5">
                ₹{orderStats.gross_revenue.toLocaleString('en-IN')}
              </h3>
              <p className="text-xs text-gray-400 mt-0.5">{orderStats.total_orders} total orders</p>
            </div>
          </div>

          <div className="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm flex items-center gap-4">
            <div className="p-3 bg-indigo-50 text-indigo-600 rounded-xl">
              <Store className="w-6 h-6" />
            </div>
            <div>
              <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider">
                Sellers
              </p>
              <h3 className="text-xl font-black text-gray-900 mt-0.5">
                {userStats.total_sellers}
              </h3>
              <p className="text-xs text-amber-600 font-semibold mt-0.5">
                {userStats.pending_sellers} pending review
              </p>
            </div>
          </div>

          <div className="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm flex items-center gap-4">
            <div className="p-3 bg-blue-50 text-blue-600 rounded-xl">
              <Users className="w-6 h-6" />
            </div>
            <div>
              <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider">
                Customers
              </p>
              <h3 className="text-xl font-black text-gray-900 mt-0.5">
                {userStats.total_customers}
              </h3>
              <p className="text-xs text-gray-400 mt-0.5">Registered accounts</p>
            </div>
          </div>

          <div className="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm flex items-center gap-4">
            <div className="p-3 bg-purple-50 text-purple-600 rounded-xl">
              <Package className="w-6 h-6" />
            </div>
            <div>
              <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider">
                Catalog Items
              </p>
              <h3 className="text-xl font-black text-gray-900 mt-0.5">
                {catalogStats.total_products}
              </h3>
              <p className="text-xs text-gray-400 mt-0.5">
                {catalogStats.total_inventory_units} units in stock
              </p>
            </div>
          </div>

          <div className="bg-white p-5 rounded-2xl border border-gray-100 shadow-sm flex items-center gap-4 col-span-2 lg:col-span-1">
            <div className="p-3 bg-cyan-50 text-cyan-600 rounded-xl">
              <Layers className="w-6 h-6" />
            </div>
            <div>
              <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider">
                Categories
              </p>
              <h3 className="text-xl font-black text-gray-900 mt-0.5">
                {categories.length}
              </h3>
              <p className="text-xs text-gray-400 mt-0.5">Active tech niches</p>
            </div>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="flex border-b border-gray-200 gap-6 overflow-x-auto">
          <button
            onClick={() => setActiveTab('sellers')}
            className={`pb-3 text-sm font-bold flex items-center gap-2 border-b-2 whitespace-nowrap transition-colors ${
              activeTab === 'sellers'
                ? 'border-indigo-600 text-indigo-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
          >
            <Store className="w-4 h-4" /> Seller Approvals ({userStats.pending_sellers} Pending)
          </button>
          <button
            onClick={() => setActiveTab('categories')}
            className={`pb-3 text-sm font-bold flex items-center gap-2 border-b-2 whitespace-nowrap transition-colors ${
              activeTab === 'categories'
                ? 'border-indigo-600 text-indigo-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
          >
            <Layers className="w-4 h-4" /> Category Management ({categories.length})
          </button>
          <button
            onClick={() => setActiveTab('customers')}
            className={`pb-3 text-sm font-bold flex items-center gap-2 border-b-2 whitespace-nowrap transition-colors ${
              activeTab === 'customers'
                ? 'border-indigo-600 text-indigo-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
          >
            <Users className="w-4 h-4" /> Customers ({customers.length})
          </button>
          <button
            onClick={() => setActiveTab('orders')}
            className={`pb-3 text-sm font-bold flex items-center gap-2 border-b-2 whitespace-nowrap transition-colors ${
              activeTab === 'orders'
                ? 'border-indigo-600 text-indigo-600'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
          >
            <ShoppingBag className="w-4 h-4" /> Global Orders ({orders.length})
          </button>
        </div>

        {/* TAB 1: SELLER APPROVALS & MODERATION */}
        {activeTab === 'sellers' && (
          <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
            <div className="p-4 border-b border-gray-100 flex items-center justify-between gap-4">
              <div className="flex items-center gap-2">
                <span className="text-xs font-semibold text-gray-500 uppercase">Filter Status:</span>
                <select
                  value={sellerStatusFilter}
                  onChange={(e) => setSellerStatusFilter(e.target.value)}
                  className="px-3 py-1.5 border border-gray-200 rounded-lg text-xs font-medium bg-white outline-none focus:ring-2 focus:ring-indigo-500"
                >
                  <option value="">All Statuses ({sellers.length})</option>
                  <option value="pending">Pending Approval</option>
                  <option value="approved">Approved</option>
                  <option value="suspended">Suspended</option>
                  <option value="rejected">Rejected</option>
                </select>
              </div>
            </div>

            {sellersLoading ? (
              <div className="p-12 text-center text-gray-400">
                <div className="w-8 h-8 border-4 border-indigo-600 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
                Loading seller accounts...
              </div>
            ) : sellers.length === 0 ? (
              <div className="p-12 text-center text-gray-400">
                <Store className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                <p className="text-sm font-medium">No seller accounts found matching this filter.</p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm text-gray-600">
                  <thead className="bg-gray-50/70 text-xs uppercase font-semibold text-gray-500 border-b border-gray-100">
                    <tr>
                      <th className="px-6 py-3.5">Business & Contact</th>
                      <th className="px-4 py-3.5">Contact Info</th>
                      <th className="px-4 py-3.5">Description</th>
                      <th className="px-4 py-3.5">Status</th>
                      <th className="px-6 py-3.5 text-right">Moderation Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-100">
                    {sellers.map((s) => {
                      const sp = s.seller_profile || {};
                      const status = sp.status || (s.is_approved ? 'approved' : 'pending');
                      const isUpdating = updatingSellerId === s.id;

                      return (
                        <tr key={s.id} className="hover:bg-gray-50/50 transition-colors">
                          <td className="px-6 py-4">
                            <div className="font-bold text-gray-900">
                              {sp.business_name || s.name}
                            </div>
                            <div className="text-xs text-gray-400">Owner: {s.name}</div>
                          </td>

                          <td className="px-4 py-4">
                            <div className="text-xs text-gray-700">{s.email}</div>
                            <div className="text-xs text-gray-400">
                              Ph: {sp.contact_phone || s.phone || 'N/A'}
                            </div>
                          </td>

                          <td className="px-4 py-4 max-w-xs">
                            <p className="text-xs text-gray-600 line-clamp-2">
                              {sp.business_description || 'No description provided.'}
                            </p>
                            {sp.admin_notes && (
                              <p className="text-[11px] text-indigo-600 mt-1 italic">
                                Note: {sp.admin_notes}
                              </p>
                            )}
                          </td>

                          <td className="px-4 py-4">
                            <span
                              className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold capitalize ${
                                status === 'approved'
                                  ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                                  : status === 'pending'
                                  ? 'bg-amber-50 text-amber-700 border border-amber-200'
                                  : 'bg-red-50 text-red-700 border border-red-200'
                              }`}
                            >
                              {status}
                            </span>
                          </td>

                          <td className="px-6 py-4 text-right">
                            <div className="flex items-center justify-end gap-2">
                              {status !== 'approved' && (
                                <button
                                  onClick={() =>
                                    handleModerateSeller(s.id, 'approved', sp.business_name || s.name)
                                  }
                                  disabled={isUpdating}
                                  className="px-3 py-1 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg text-xs font-semibold transition-colors"
                                >
                                  Approve
                                </button>
                              )}
                              {status === 'pending' && (
                                <button
                                  onClick={() =>
                                    handleModerateSeller(s.id, 'rejected', sp.business_name || s.name)
                                  }
                                  disabled={isUpdating}
                                  className="px-3 py-1 bg-red-600 hover:bg-red-700 text-white rounded-lg text-xs font-semibold transition-colors"
                                >
                                  Reject
                                </button>
                              )}
                              {status === 'approved' && (
                                <button
                                  onClick={() =>
                                    handleModerateSeller(s.id, 'suspended', sp.business_name || s.name)
                                  }
                                  disabled={isUpdating}
                                  className="px-3 py-1 bg-amber-600 hover:bg-amber-700 text-white rounded-lg text-xs font-semibold transition-colors"
                                >
                                  Suspend
                                </button>
                              )}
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

        {/* TAB 2: CATEGORY MANAGEMENT */}
        {activeTab === 'categories' && (
          <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
            <div className="p-4 border-b border-gray-100 flex items-center justify-between">
              <div>
                <h3 className="text-base font-bold text-gray-900">Electronics Taxonomy</h3>
                <p className="text-xs text-gray-500">
                  Manage the categories displayed in the catalog and navigation.
                </p>
              </div>
              <button
                onClick={() => {
                  setSelectedCategory(null);
                  setIsCategoryModalOpen(true);
                }}
                className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-xs font-semibold shadow-sm flex items-center gap-1.5"
              >
                <Plus className="w-4 h-4" /> Add Category
              </button>
            </div>

            {categoriesLoading ? (
              <div className="p-12 text-center text-gray-400">
                <div className="w-8 h-8 border-4 border-indigo-600 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
                Loading categories...
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 p-6">
                {categories.map((c) => (
                  <div
                    key={c.id || c.slug}
                    className="p-4 rounded-xl border border-gray-200 hover:border-indigo-200 hover:shadow-md transition-all flex flex-col justify-between bg-white group"
                  >
                    <div>
                      <div className="flex items-center justify-between mb-2">
                        <span className="p-2 bg-indigo-50 text-indigo-600 rounded-lg text-xs font-mono font-bold">
                          {c.icon || 'Cpu'}
                        </span>
                        <span className="text-[10px] font-mono text-gray-400 bg-gray-50 px-2 py-0.5 rounded">
                          /{c.slug}
                        </span>
                      </div>
                      <h4 className="font-bold text-gray-900 text-sm group-hover:text-indigo-600 transition-colors">
                        {c.name}
                      </h4>
                      <p className="text-xs text-gray-500 mt-1 line-clamp-2">
                        {c.description || 'No description provided.'}
                      </p>
                    </div>

                    <div className="flex items-center justify-end gap-2 pt-3 mt-3 border-t border-gray-100">
                      <button
                        onClick={() => {
                          setSelectedCategory(c);
                          setIsCategoryModalOpen(true);
                        }}
                        className="p-1 text-gray-400 hover:text-indigo-600 rounded"
                        title="Edit Category"
                      >
                        <Edit className="w-4 h-4" />
                      </button>
                      <button
                        onClick={() => handleDeleteCategory(c.id, c.name)}
                        className="p-1 text-gray-400 hover:text-red-600 rounded"
                        title="Delete Category"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* TAB 3: CUSTOMER ACCOUNTS */}
        {activeTab === 'customers' && (
          <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
            <div className="p-4 border-b border-gray-100 flex items-center justify-between">
              <div className="relative w-72">
                <Search className="w-4 h-4 text-gray-400 absolute left-3 top-3" />
                <input
                  type="text"
                  placeholder="Search customer name, email..."
                  value={customerSearch}
                  onChange={(e) => setCustomerSearch(e.target.value)}
                  className="w-full pl-9 pr-4 py-2 border border-gray-200 rounded-xl text-sm focus:ring-2 focus:ring-indigo-500 outline-none"
                />
              </div>
              <div className="text-xs text-gray-500">
                Total Registered: {customers.length} customers
              </div>
            </div>

            {customersLoading ? (
              <div className="p-12 text-center text-gray-400">
                <div className="w-8 h-8 border-4 border-indigo-600 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
                Loading customer list...
              </div>
            ) : filteredCustomers.length === 0 ? (
              <div className="p-12 text-center text-gray-400">
                <Users className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                <p className="text-sm font-medium">No customers found.</p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm text-gray-600">
                  <thead className="bg-gray-50/70 text-xs uppercase font-semibold text-gray-500 border-b border-gray-100">
                    <tr>
                      <th className="px-6 py-3.5">Customer Name</th>
                      <th className="px-4 py-3.5">Email</th>
                      <th className="px-4 py-3.5">Phone</th>
                      <th className="px-4 py-3.5">Registered Date</th>
                      <th className="px-4 py-3.5">Role</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-100">
                    {filteredCustomers.map((c) => (
                      <tr key={c.id} className="hover:bg-gray-50/50 transition-colors">
                        <td className="px-6 py-4 font-bold text-gray-900">{c.name}</td>
                        <td className="px-4 py-4 text-xs font-mono text-gray-700">{c.email}</td>
                        <td className="px-4 py-4 text-xs">{c.phone || 'Not provided'}</td>
                        <td className="px-4 py-4 text-xs text-gray-400">
                          {c.created_at ? new Date(c.created_at).toLocaleDateString() : 'N/A'}
                        </td>
                        <td className="px-4 py-4">
                          <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-blue-50 text-blue-700 capitalize">
                            {c.role}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}

        {/* TAB 4: GLOBAL PLATFORM ORDERS */}
        {activeTab === 'orders' && (
          <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
            <div className="p-4 border-b border-gray-100 flex items-center justify-between gap-4">
              <div className="flex items-center gap-2">
                <span className="text-xs font-semibold text-gray-500 uppercase">Status Filter:</span>
                <select
                  value={orderStatusFilter}
                  onChange={(e) => setOrderStatusFilter(e.target.value)}
                  className="px-3 py-1.5 border border-gray-200 rounded-lg text-xs font-medium bg-white outline-none focus:ring-2 focus:ring-indigo-500"
                >
                  <option value="">All Orders ({orders.length})</option>
                  <option value="pending">Pending</option>
                  <option value="processing">Processing</option>
                  <option value="shipped">Shipped</option>
                  <option value="delivered">Delivered</option>
                  <option value="cancelled">Cancelled</option>
                </select>
              </div>
            </div>

            {ordersLoading ? (
              <div className="p-12 text-center text-gray-400">
                <div className="w-8 h-8 border-4 border-indigo-600 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
                Loading global orders...
              </div>
            ) : orders.length === 0 ? (
              <div className="p-12 text-center text-gray-400">
                <ShoppingBag className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                <p className="text-sm font-medium">No orders found.</p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm text-gray-600">
                  <thead className="bg-gray-50/70 text-xs uppercase font-semibold text-gray-500 border-b border-gray-100">
                    <tr>
                      <th className="px-6 py-3.5">Order Number</th>
                      <th className="px-4 py-3.5">Customer</th>
                      <th className="px-4 py-3.5">Date</th>
                      <th className="px-4 py-3.5">Total Amount</th>
                      <th className="px-4 py-3.5">Status</th>
                      <th className="px-6 py-3.5 text-right">Admin Override</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-100">
                    {orders.map((o) => {
                      const isUpdating = updatingOrderId === o.id;

                      return (
                        <tr key={o.id} className="hover:bg-gray-50/50 transition-colors">
                          <td className="px-6 py-4 font-mono font-bold text-gray-900">
                            {o.order_number}
                          </td>
                          <td className="px-4 py-4">
                            <div className="font-semibold text-gray-900">{o.user_name}</div>
                            <div className="text-xs text-gray-400">{o.user_email}</div>
                          </td>
                          <td className="px-4 py-4 text-xs text-gray-500">
                            {new Date(o.created_at).toLocaleDateString()}
                          </td>
                          <td className="px-4 py-4 font-bold text-gray-900">
                            ₹{o.total_amount?.toLocaleString('en-IN')}
                          </td>
                          <td className="px-4 py-4">
                            <span
                              className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold capitalize ${
                                o.order_status === 'delivered'
                                  ? 'bg-emerald-50 text-emerald-700'
                                  : o.order_status === 'shipped'
                                  ? 'bg-blue-50 text-blue-700'
                                  : o.order_status === 'cancelled'
                                  ? 'bg-red-50 text-red-700'
                                  : 'bg-amber-50 text-amber-700'
                              }`}
                            >
                              {o.order_status}
                            </span>
                          </td>
                          <td className="px-6 py-4 text-right">
                            <div className="flex items-center justify-end gap-2">
                              <select
                                value={o.order_status}
                                disabled={isUpdating}
                                onChange={(e) => handleUpdateOrderStatus(o.id, e.target.value)}
                                className="text-xs px-2.5 py-1 border border-gray-300 rounded-lg bg-white outline-none focus:ring-2 focus:ring-indigo-500"
                              >
                                <option value="pending">Pending</option>
                                <option value="processing">Processing</option>
                                <option value="shipped">Shipped</option>
                                <option value="delivered">Delivered</option>
                                <option value="cancelled">Cancelled</option>
                              </select>
                              {isUpdating && (
                                <div className="w-4 h-4 border-2 border-indigo-600 border-t-transparent rounded-full animate-spin"></div>
                              )}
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
      </div>

      {/* Category Creation / Edit Modal */}
      <CategoryModal
        isOpen={isCategoryModalOpen}
        onClose={() => setIsCategoryModalOpen(false)}
        onSaved={() => {
          fetchCategories();
          fetchAllStats();
          setNotification({
            type: 'success',
            text: selectedCategory
              ? 'Category updated successfully.'
              : 'New category added to taxonomy!',
          });
        }}
        categoryToEdit={selectedCategory}
      />
    </div>
  );
}
