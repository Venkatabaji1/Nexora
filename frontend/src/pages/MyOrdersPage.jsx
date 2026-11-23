import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { 
  Package, 
  Clock, 
  Truck, 
  CheckCircle, 
  XCircle, 
  AlertCircle, 
  ChevronDown, 
  ChevronUp, 
  RotateCcw,
  ArrowRight 
} from 'lucide-react';
import { orderService } from '../services/orderService';

const STATUS_CONFIG = {
  pending: { label: 'Pending Dispatch', bg: 'bg-amber-50', text: 'text-amber-700', border: 'border-amber-200' },
  processing: { label: 'Processing', bg: 'bg-sky-50', text: 'text-sky-700', border: 'border-sky-200' },
  shipped: { label: 'In Transit', bg: 'bg-indigo-50', text: 'text-indigo-700', border: 'border-indigo-200' },
  delivered: { label: 'Delivered', bg: 'bg-emerald-50', text: 'text-emerald-700', border: 'border-emerald-200' },
  cancelled: { label: 'Cancelled', bg: 'bg-rose-50', text: 'text-rose-700', border: 'border-rose-200' },
};

export default function MyOrdersPage() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [expandedOrder, setExpandedOrder] = useState(null);
  const [cancellingId, setCancellingId] = useState(null);
  const [feedback, setFeedback] = useState({ error: '', success: '' });

  const loadOrders = async () => {
    setLoading(true);
    try {
      const data = await orderService.getMyOrders();
      setOrders(data?.orders || []);
    } catch (err) {
      console.error('Failed to load orders:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadOrders();
  }, []);

  const handleCancelOrder = async (orderId) => {
    if (!window.confirm('Are you sure you want to cancel this order? Reserved items will be returned to stock.')) {
      return;
    }

    setFeedback({ error: '', success: '' });
    setCancellingId(orderId);

    try {
      await orderService.cancelOrder(orderId, 'Cancelled by customer from order history.');
      setFeedback({ error: '', success: 'Order cancelled successfully. Stock has been restored.' });
      loadOrders();
    } catch (err) {
      setFeedback({
        error: err.response?.data?.detail || 'Failed to cancel order.',
        success: '',
      });
    } finally {
      setCancellingId(null);
    }
  };

  if (loading) {
    return (
      <div className="max-w-5xl mx-auto px-4 py-12 animate-pulse space-y-6">
        <div className="h-8 bg-slate-200 rounded w-1/4"></div>
        <div className="h-40 bg-slate-200 rounded-3xl"></div>
        <div className="h-40 bg-slate-200 rounded-3xl"></div>
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto px-4 py-8 space-y-8">
      
      {/* Header */}
      <div className="flex items-center justify-between pb-6 border-b border-slate-200">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight flex items-center space-x-3">
            <Package className="w-8 h-8 text-brand-600" />
            <span>My Orders</span>
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Track fulfillment, manage deliveries, and review purchase history
          </p>
        </div>
        <Link to="/products" className="text-xs font-bold text-brand-600 hover:underline">
          Shop More
        </Link>
      </div>

      {feedback.error && (
        <div className="p-4 bg-rose-50 border border-rose-200 text-rose-700 text-xs rounded-2xl flex items-center space-x-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{feedback.error}</span>
        </div>
      )}

      {feedback.success && (
        <div className="p-4 bg-emerald-50 border border-emerald-200 text-emerald-700 text-xs rounded-2xl flex items-center space-x-2">
          <CheckCircle className="w-4 h-4 shrink-0" />
          <span>{feedback.success}</span>
        </div>
      )}

      {orders.length === 0 ? (
        <div className="bg-white rounded-3xl border border-dashed border-slate-300 p-16 text-center max-w-lg mx-auto space-y-5">
          <div className="w-16 h-16 rounded-full bg-slate-100 text-slate-400 flex items-center justify-center mx-auto">
            <Package className="w-8 h-8" />
          </div>
          <div>
            <h2 className="text-lg font-bold text-slate-800">No Orders Placed Yet</h2>
            <p className="text-xs text-slate-500 mt-1">
              Your purchased electronics and tracking updates will appear here.
            </p>
          </div>
          <Link
            to="/products"
            className="inline-flex items-center space-x-2 bg-brand-600 hover:bg-brand-500 text-white font-bold text-xs px-6 py-3 rounded-full transition shadow-md"
          >
            <span>Start Shopping</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      ) : (
        <div className="space-y-6">
          {orders.map((order) => {
            const statusInfo = STATUS_CONFIG[order.order_status] || STATUS_CONFIG.pending;
            const isExpanded = expandedOrder === order.id;
            const canCancel = ['pending', 'processing'].includes(order.order_status);

            return (
              <div
                key={order.id}
                className="bg-white rounded-3xl border border-slate-200/80 shadow-sm overflow-hidden hover:border-slate-300 transition"
              >
                {/* Order Top Bar */}
                <div className="p-5 sm:p-6 bg-slate-50/50 border-b border-slate-100 flex flex-wrap items-center justify-between gap-4">
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Order Reference</span>
                    <p className="text-base font-extrabold text-slate-900 font-mono">{order.order_number}</p>
                    <span className="text-xs text-slate-400">
                      Placed on {new Date(order.created_at).toLocaleDateString()}
                    </span>
                  </div>

                  <div className="flex items-center space-x-3">
                    <span className={`text-xs font-bold px-3 py-1 rounded-full border ${statusInfo.bg} ${statusInfo.text} ${statusInfo.border}`}>
                      {statusInfo.label}
                    </span>

                    <button
                      onClick={() => setExpandedOrder(isExpanded ? null : order.id)}
                      className="p-1.5 rounded-xl border border-slate-200 hover:bg-white text-slate-600 transition"
                    >
                      {isExpanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                    </button>
                  </div>
                </div>

                {/* Items Summary */}
                <div className="p-5 sm:p-6 space-y-4">
                  <div className="space-y-3">
                    {order.items.map((it, idx) => (
                      <div key={idx} className="flex items-center justify-between text-xs">
                        <div className="flex items-center space-x-3 truncate">
                          <div className="w-12 h-12 bg-slate-50 rounded-xl p-1 shrink-0 border border-slate-100 flex items-center justify-center">
                            <img src={it.image || 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=100&q=80'} alt="" className="object-contain w-full h-full" />
                          </div>
                          <div className="truncate">
                            <p className="font-bold text-slate-900 truncate">{it.title}</p>
                            <p className="text-slate-400">Qty: {it.quantity} × ₹{Number(it.final_price).toLocaleString('en-IN')}</p>
                          </div>
                        </div>
                        <span className="font-bold text-slate-900 ml-4 shrink-0">
                          ₹{Number(it.subtotal).toLocaleString('en-IN')}
                        </span>
                      </div>
                    ))}
                  </div>

                  {/* Pricing Total & Actions Bar */}
                  <div className="pt-4 border-t border-slate-100 flex flex-wrap items-center justify-between gap-4">
                    <div>
                      <span className="text-[11px] text-slate-400 block">Total Amount ({order.payment_method})</span>
                      <span className="text-lg font-extrabold text-slate-900">
                        ₹{Number(order.final_total).toLocaleString('en-IN')}
                      </span>
                    </div>

                    <div className="flex items-center space-x-3">
                      {canCancel && (
                        <button
                          disabled={cancellingId === order.id}
                          onClick={() => handleCancelOrder(order.id)}
                          className="text-xs font-bold text-rose-600 border border-rose-200 hover:bg-rose-50 px-4 py-2 rounded-xl transition disabled:opacity-40"
                        >
                          {cancellingId === order.id ? 'Cancelling...' : 'Cancel Order'}
                        </button>
                      )}
                    </div>
                  </div>
                </div>

                {/* Expanded Details: Tracking Timeline & Address */}
                {isExpanded && (
                  <div className="p-6 bg-slate-50 border-t border-slate-100 grid grid-cols-1 md:grid-cols-2 gap-6 text-xs text-slate-600">
                    <div>
                      <h4 className="font-bold text-slate-900 mb-2">Delivery Address</h4>
                      <p className="font-semibold text-slate-800">{order.shipping_address?.full_name}</p>
                      <p>{order.shipping_address?.street_address}</p>
                      <p>{order.shipping_address?.city}, {order.shipping_address?.state} - {order.shipping_address?.postal_code}</p>
                      <p className="text-slate-400 mt-1">Contact: {order.shipping_address?.phone}</p>
                    </div>

                    <div>
                      <h4 className="font-bold text-slate-900 mb-2">Status Timeline</h4>
                      <div className="space-y-2 border-l-2 border-brand-500 pl-3">
                        {order.status_history?.map((sh, sIdx) => (
                          <div key={sIdx} className="space-y-0.5">
                            <span className="font-bold text-slate-800 capitalize">{sh.status}</span>
                            <span className="text-[10px] text-slate-400 block">
                              {new Date(sh.timestamp).toLocaleString()}
                            </span>
                            {sh.note && <p className="text-[11px] text-slate-500">{sh.note}</p>}
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
