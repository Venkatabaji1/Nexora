import React from 'react';
import { Sparkles, MessageSquare } from 'lucide-react';

export default function ChatbotLauncher({ onClick, isOpen }) {
  if (isOpen) return null;

  return (
    <button
      onClick={onClick}
      className="fixed bottom-6 right-6 z-40 group flex items-center gap-2.5 bg-gradient-to-r from-indigo-600 via-purple-600 to-indigo-700 text-white px-4 py-3 rounded-full shadow-xl shadow-indigo-500/30 hover:shadow-indigo-500/50 hover:scale-105 active:scale-95 transition-all duration-200 border border-white/20"
      title="Ask Nexora AI Shopping Assistant"
    >
      <div className="relative">
        <Sparkles className="w-5 h-5 text-yellow-300 animate-pulse" />
        <span className="absolute -top-1 -right-1 w-2.5 h-2.5 bg-emerald-400 border-2 border-indigo-700 rounded-full"></span>
      </div>
      <span className="text-xs sm:text-sm font-bold tracking-wide hidden sm:inline">
        Ask Nexora AI
      </span>
      <span className="sm:hidden text-xs font-bold">AI</span>
    </button>
  );
}
