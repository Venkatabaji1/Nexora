import React from 'react';
import { useParams, useLocation, Link } from 'react-router-dom';
import { CheckCircle2, Package, ArrowRight, Truck, ShieldCheck } from 'lucide-react';

export default function OrderSuccessPage() {
  const { orderNumber } = useParams();
  const location = useLocation();
  const order = location.state?.order;

  return (
    <div className="max-w-3xl mx-auto px-4 py-16 text-center space-y-8">
      
      {/* Success Badge */}
      <div className="w-20 h-20 rounded-full bg-emerald-100 text-emerald-600 flex items-center justify-center mx-auto shadow-lg shadow-emerald-500/10 animate-in zoom-in">
        <CheckCircle2 className="w-10 h-10" />
      </div>

      <div className="space-y-2">
        <span className="text-xs font-extrabold uppercase tracking-widest text-emerald-600">Order Confirmed</span>
        <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">Thank You for Your Order!</h1>
        <p className="text-xs text-slate-500 max-w-md mx-auto leading-relaxed">
          Your electronic gear has been reserved in MongoDB, inventory was decremented atomically, and certified merchants are preparing your shipment.
        </p>
      </div>

      {/* Order Reference Card */}
      <div className="bg-white rounded-3xl border border-slate-200/80 p-6 sm:p-8 text-left shadow-sm space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-slate-100 gap-2">
          <div>
            <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Order Reference</span>
            <p className="text-lg font-extrabold text-brand-600 font-mono tracking-tight">{orderNumber}</p>
          </div>
          <span className="inline-flex items-center text-xs font-bold px-3 py-1 rounded-full bg-amber-50 text-amber-700 self-start sm:self-auto">
            Status: Pending Dispatch
          </span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 text-xs text-slate-600">
          <div>
            <span className="font-bold text-slate-800 block mb-1">Shipping Details</span>
            <p className="text-slate-700 font-semibold">{order?.shipping_address?.full_name}</p>
            <p>{order?.shipping_address?.street_address}</p>
            <p>{order?.shipping_address?.city}, {order?.shipping_address?.state} - {order?.shipping_address?.postal_code}</p>
            <p className="text-slate-400 mt-1">Phone: {order?.shipping_address?.phone}</p>
          </div>

          <div>
            <span className="font-bold text-slate-800 block mb-1">Payment & Total</span>
            <p className="text-slate-700 font-semibold">{order?.payment_method || 'Cash on Delivery'}</p>
            <p className="text-slate-400">Payment Status: <span className="text-amber-600 font-bold uppercase">Pending upon Delivery</span></p>
            <p className="text-base font-extrabold text-slate-900 mt-2">
              Total: ₹{Number(order?.final_total || 0).toLocaleString('en-IN')}
            </p>
          </div>
        </div>

        <div className="p-4 bg-slate-50 rounded-2xl flex items-center space-x-3 text-xs text-slate-600">
          <Truck className="w-5 h-5 text-brand-600 shrink-0" />
          <span>Estimated Delivery: Within 2-4 business days via Express Courier.</span>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
        <Link
          to="/customer/orders"
          className="w-full sm:w-auto bg-slate-900 hover:bg-brand-600 text-white font-bold text-xs px-6 py-3.5 rounded-full transition flex items-center justify-center space-x-2"
        >
          <Package className="w-4 h-4" />
          <span>View My Order History</span>
        </Link>

        <Link
          to="/products"
          className="w-full sm:w-auto bg-white border border-slate-200 hover:bg-slate-50 text-slate-800 font-bold text-xs px-6 py-3.5 rounded-full transition flex items-center justify-center space-x-2"
        >
          <span>Continue Shopping</span>
          <ArrowRight className="w-4 h-4" />
        </Link>
      </div>
    </div>
  );
}
