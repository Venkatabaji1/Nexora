import React from 'react';
import { Star } from 'lucide-react';

export default function RatingStars({ rating = 0, size = 'sm', showNumber = true, reviewCount = null }) {
  const iconSize = size === 'lg' ? 'w-5 h-5' : size === 'md' ? 'w-4 h-4' : 'w-3.5 h-3.5';
  const numericRating = Number(rating) || 0;

  return (
    <div className="flex items-center space-x-1">
      <div className="flex items-center text-amber-400">
        {[1, 2, 3, 4, 5].map((star) => {
          const isFilled = star <= Math.round(numericRating);
          return (
            <Star
              key={star}
              className={`${iconSize} ${
                isFilled ? 'fill-amber-400 text-amber-400' : 'text-slate-300'
              }`}
            />
          );
        })}
      </div>
      {showNumber && (
        <span className="text-xs font-bold text-slate-700 ml-1">
          {numericRating > 0 ? numericRating.toFixed(1) : 'New'}
        </span>
      )}
      {reviewCount !== null && (
        <span className="text-xs text-slate-400">
          ({reviewCount})
        </span>
      )}
    </div>
  );
}
