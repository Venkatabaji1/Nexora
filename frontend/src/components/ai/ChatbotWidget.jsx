import React, { useState, useEffect, useRef } from 'react';
import {
  Sparkles,
  X,
  Send,
  ShoppingBag,
  ExternalLink,
  RotateCcw,
  Bot,
  User,
  Star,
  ChevronRight,
  Maximize2,
  Minimize2,
} from 'lucide-react';
import { Link } from 'react-router-dom';
import { aiService } from '../../services/aiService';
import { useAuth } from '../../context/AuthContext';
import { useCart } from '../../context/CartContext';

export default function ChatbotWidget({ isOpen, onClose, initialQuery = '' }) {
  const { user } = useAuth();
  const { addToCart } = useCart();
  const [messages, setMessages] = useState([
    {
      id: 'welcome',
      sender: 'assistant',
      text: "👋 Hi! I'm **Nexora AI**, your personal electronics advisor. Tell me your budget, preferred brands, or specs (e.g. *'Best laptops for programming under ₹80,000'*), and I'll find the best options in real-time!",
      products: [],
      suggestedQueries: [
        'Best gaming laptops under ₹1,00,000',
        'Noise cancelling headphones for flights',
        'Smartwatches with AMOLED under ₹5,000',
        'Top 5G smartphones with fast charging',
      ],
    },
  ]);
  const [inputText, setInputText] = useState('');
  const [loading, setLoading] = useState(false);
  const [conversationId, setConversationId] = useState(null);
  const [isExpanded, setIsExpanded] = useState(false);
  const [addedItemIds, setAddedItemIds] = useState(new Set());
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    if (isOpen) {
      setTimeout(() => {
        inputRef.current?.focus();
        scrollToBottom();
      }, 100);
    }
  }, [isOpen]);

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  useEffect(() => {
    if (initialQuery && isOpen) {
      handleSendMessage(initialQuery);
    }
  }, [initialQuery, isOpen]);

  const handleSendMessage = async (textToSend) => {
    const query = (textToSend || inputText).trim();
    if (!query || loading) return;

    setInputText('');
    const userMsgId = 'msg-' + Date.now();
    const newMsg = {
      id: userMsgId,
      sender: 'user',
      text: query,
      products: [],
    };

    setMessages((prev) => [...prev, newMsg]);
    setLoading(true);

    try {
      const data = await aiService.chat(
        query,
        conversationId,
        user?.id || null
      );

      if (data.conversation_id) {
        setConversationId(data.conversation_id);
      }

      const botMsg = {
        id: 'bot-' + Date.now(),
        sender: 'assistant',
        text: data.reply,
        products: data.recommended_products || [],
        suggestedQueries: data.suggested_queries || [],
      };

      setMessages((prev) => [...prev, botMsg]);
    } catch (err) {
      const errorMsg = {
        id: 'err-' + Date.now(),
        sender: 'assistant',
        text: "I'm having a brief issue reaching our electronics engine. Please try asking again in a moment!",
        products: [],
        suggestedQueries: ['Trending electronics', 'Show top rated products'],
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  const handleAddToCart = async (prod) => {
    try {
      await addToCart(prod.id, 1, prod);
      setAddedItemIds((prev) => new Set(prev).add(prod.id));
      setTimeout(() => {
        setAddedItemIds((prev) => {
          const next = new Set(prev);
          next.delete(prod.id);
          return next;
        });
      }, 2500);
    } catch (err) {
      console.error('Failed to add from AI card', err);
    }
  };

  const handleResetChat = () => {
    setMessages([
      {
        id: 'welcome-new',
        sender: 'assistant',
        text: "Conversation refreshed! What electronic device can I help you find today?",
        products: [],
        suggestedQueries: [
          'Best laptops under ₹70,000',
          'Sony wireless headphones',
          'Mechanical gaming keyboards',
        ],
      },
    ]);
    setConversationId(null);
  };

  if (!isOpen) return null;

  return (
    <div
      className={`fixed z-50 transition-all duration-300 ease-in-out ${
        isExpanded
          ? 'inset-4 md:inset-10'
          : 'bottom-4 right-4 sm:bottom-6 sm:right-6 w-[95vw] sm:w-[440px] h-[600px] max-h-[85vh]'
      } bg-white rounded-3xl shadow-2xl border border-indigo-100 flex flex-col overflow-hidden animate-slideUp`}
    >
      {/* Chatbot Header */}
      <div className="bg-gradient-to-r from-indigo-600 via-purple-600 to-indigo-700 text-white p-4 flex items-center justify-between shrink-0 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="relative">
            <div className="w-10 h-10 rounded-2xl bg-white/10 backdrop-blur-md flex items-center justify-center border border-white/20 shadow-inner">
              <Bot className="w-6 h-6 text-yellow-300" />
            </div>
            <span className="absolute -bottom-0.5 -right-0.5 w-3 h-3 bg-emerald-400 border-2 border-indigo-700 rounded-full"></span>
          </div>
          <div>
            <div className="flex items-center gap-1.5">
              <h3 className="font-bold text-sm tracking-wide">Nexora AI Advisor</h3>
              <Sparkles className="w-3.5 h-3.5 text-yellow-300 fill-yellow-300" />
            </div>
            <p className="text-[11px] text-indigo-100 font-medium">Real-time dynamic smart discovery</p>
          </div>
        </div>

        <div className="flex items-center gap-1">
          <button
            onClick={handleResetChat}
            className="p-1.5 text-indigo-100 hover:text-white hover:bg-white/10 rounded-lg transition-colors"
            title="Reset Conversation"
          >
            <RotateCcw className="w-4 h-4" />
          </button>
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="p-1.5 text-indigo-100 hover:text-white hover:bg-white/10 rounded-lg transition-colors hidden sm:block"
            title={isExpanded ? 'Collapse' : 'Expand'}
          >
            {isExpanded ? <Minimize2 className="w-4 h-4" /> : <Maximize2 className="w-4 h-4" />}
          </button>
          <button
            onClick={onClose}
            className="p-1.5 text-indigo-100 hover:text-white hover:bg-white/10 rounded-lg transition-colors"
            title="Close Assistant"
          >
            <X className="w-5 h-5" />
          </button>
        </div>
      </div>

      {/* Message History */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-slate-50/60">
        {messages.map((msg) => {
          const isUser = msg.sender === 'user';

          return (
            <div
              key={msg.id}
              className={`flex gap-2.5 ${isUser ? 'justify-end' : 'justify-start'}`}
            >
              {!isUser && (
                <div className="w-7 h-7 rounded-xl bg-gradient-to-tr from-indigo-600 to-purple-600 text-white flex items-center justify-center shrink-0 mt-0.5 shadow-sm">
                  <Bot className="w-4 h-4 text-yellow-300" />
                </div>
              )}

              <div className={`max-w-[85%] space-y-3`}>
                {/* Bubble Text */}
                <div
                  className={`p-3.5 rounded-2xl text-xs sm:text-sm leading-relaxed shadow-sm ${
                    isUser
                      ? 'bg-indigo-600 text-white rounded-br-none'
                      : 'bg-white text-gray-800 border border-gray-100 rounded-bl-none whitespace-pre-line'
                  }`}
                >
                  {msg.text}
                </div>

                {/* Grounded Dynamic Product Cards */}
                {msg.products && msg.products.length > 0 && (
                  <div className="space-y-2 pt-1">
                    <p className="text-[11px] font-bold text-gray-400 uppercase tracking-wider">
                      Matched Electronics ({msg.products.length}):
                    </p>
                    <div className="grid grid-cols-1 gap-2.5">
                      {msg.products.map((prod) => {
                        const isAdded = addedItemIds.has(prod.id);

                        return (
                          <div
                            key={prod.id}
                            className="bg-white p-3 rounded-2xl border border-gray-200 hover:border-indigo-300 hover:shadow-md transition-all flex items-center justify-between gap-3 group"
                          >
                            <Link
                              to={`/product/${prod.id}`}
                              onClick={onClose}
                              className="flex items-center gap-3 flex-1 min-w-0"
                            >
                              <img
                                src={
                                  prod.image ||
                                  'https://images.unsplash.com/photo-1526738549149-8e07eca6c147'
                                }
                                alt={prod.title}
                                className="w-12 h-12 rounded-xl object-cover border border-gray-100 bg-gray-50 shrink-0"
                              />
                              <div className="min-w-0 flex-1">
                                <h4 className="text-xs font-bold text-gray-900 group-hover:text-indigo-600 transition-colors line-clamp-1">
                                  {prod.title}
                                </h4>
                                <div className="flex items-center gap-2 mt-0.5">
                                  <span className="text-xs font-black text-indigo-600">
                                    ₹{prod.final_price?.toLocaleString('en-IN')}
                                  </span>
                                  {prod.average_rating > 0 && (
                                    <span className="flex items-center text-[10px] text-amber-500 font-bold gap-0.5">
                                      <Star className="w-2.5 h-2.5 fill-amber-400 text-amber-400" />
                                      {prod.average_rating}
                                    </span>
                                  )}
                                </div>
                                {prod.key_specs && prod.key_specs.length > 0 && (
                                  <p className="text-[10px] text-gray-400 truncate mt-0.5">
                                    {prod.key_specs.join(' • ')}
                                  </p>
                                )}
                              </div>
                            </Link>

                            <button
                              onClick={() => handleAddToCart(prod)}
                              disabled={!prod.in_stock || isAdded}
                              className={`p-2 rounded-xl text-xs font-semibold shrink-0 transition-colors ${
                                isAdded
                                  ? 'bg-emerald-600 text-white'
                                  : prod.in_stock
                                  ? 'bg-indigo-50 text-indigo-600 hover:bg-indigo-600 hover:text-white'
                                  : 'bg-gray-100 text-gray-400 cursor-not-allowed'
                              }`}
                              title={isAdded ? 'Added!' : 'Add to Cart'}
                            >
                              <ShoppingBag className="w-4 h-4" />
                            </button>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                )}

                {/* Prompt Suggestion Chips */}
                {msg.suggestedQueries && msg.suggestedQueries.length > 0 && (
                  <div className="flex flex-wrap gap-1.5 pt-1">
                    {msg.suggestedQueries.map((chip, idx) => (
                      <button
                        key={idx}
                        onClick={() => handleSendMessage(chip)}
                        className="text-[11px] font-medium bg-white hover:bg-indigo-50 hover:text-indigo-600 hover:border-indigo-300 text-gray-600 px-2.5 py-1 rounded-full border border-gray-200 transition-colors shadow-2xs text-left"
                      >
                        {chip}
                      </button>
                    ))}
                  </div>
                )}
              </div>

              {isUser && (
                <div className="w-7 h-7 rounded-xl bg-slate-200 text-slate-700 flex items-center justify-center shrink-0 mt-0.5 font-bold text-xs">
                  {user?.name ? user.name[0].toUpperCase() : <User className="w-3.5 h-3.5" />}
                </div>
              )}
            </div>
          );
        })}

        {/* Typing indicator */}
        {loading && (
          <div className="flex gap-2.5 items-center text-gray-400 text-xs">
            <div className="w-7 h-7 rounded-xl bg-gradient-to-tr from-indigo-600 to-purple-600 text-white flex items-center justify-center shrink-0">
              <Bot className="w-4 h-4 text-yellow-300" />
            </div>
            <div className="bg-white px-4 py-3 rounded-2xl border border-gray-100 flex items-center gap-1.5 shadow-sm">
              <span className="w-1.5 h-1.5 bg-indigo-500 rounded-full animate-bounce [animation-delay:-0.3s]"></span>
              <span className="w-1.5 h-1.5 bg-indigo-500 rounded-full animate-bounce [animation-delay:-0.15s]"></span>
              <span className="w-1.5 h-1.5 bg-indigo-500 rounded-full animate-bounce"></span>
              <span className="ml-1 text-[11px] font-medium text-gray-500">
                Searching electronics catalog...
              </span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Form */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          handleSendMessage();
        }}
        className="p-3 border-t border-gray-100 bg-white flex items-center gap-2"
      >
        <input
          ref={inputRef}
          type="text"
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          placeholder="Ask anything (e.g. Laptops under ₹70,000)..."
          className="flex-1 px-4 py-2.5 border border-gray-200 rounded-2xl text-xs sm:text-sm focus:ring-2 focus:ring-indigo-500 outline-none transition"
          disabled={loading}
        />
        <button
          type="submit"
          disabled={loading || !inputText.trim()}
          className="p-2.5 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white rounded-2xl shadow-sm transition-colors shrink-0"
          title="Send"
        >
          <Send className="w-4 h-4" />
        </button>
      </form>
    </div>
  );
}
