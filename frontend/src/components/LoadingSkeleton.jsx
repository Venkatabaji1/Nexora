import React from 'react';

export function ProductCardSkeleton() {
  return (
    <div className="bg-white rounded-2xl border border-slate-200/80 p-4 animate-pulse flex flex-col">
      <div className="aspect-square w-full bg-slate-100 rounded-xl mb-3"></div>
      <div className="h-3 bg-slate-100 rounded w-1/4 mb-2"></div>
      <div className="h-4 bg-slate-100 rounded w-3/4 mb-2"></div>
      <div className="h-3 bg-slate-100 rounded w-1/3 mb-4"></div>
      <div className="mt-auto pt-3 border-t border-slate-100 flex items-center justify-between">
        <div className="h-6 bg-slate-100 rounded w-1/3"></div>
        <div className="w-8 h-8 bg-slate-100 rounded-xl"></div>
      </div>
    </div>
  );
}

export function ProductGridSkeleton({ count = 8 }) {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
      {Array.from({ length: count }).map((_, i) => (
        <ProductCardSkeleton key={i} />
      ))}
    </div>
  );
}
