"""
AI Shopping Assistant Chatbot Service for Nexora.
Combines Natural Language Intent Parsing, Grounded Dynamic MongoDB Search,
and Optional LLM Generation with graceful fallback.
"""

import os
import re
import uuid
import logging
from typing import Dict, Any, List, Optional
import httpx
from bson import ObjectId
from app.config.settings import settings
from app.config.db import get_products_collection
from app.services.intent_service import IntentService
from app.services.recommendation_service import serialize_summary

logger = logging.getLogger("ai_service.chat")


class ChatService:

    @classmethod
    def generate_chat_response(
        cls,
        message: str,
        conversation_id: Optional[str] = None,
        user_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Orchestrates natural language intent parsing, dynamic MongoDB catalog retrieval,
        grounded conversational synthesis, and dynamic follow-up suggestions.
        """
        conv_id = conversation_id or str(uuid.uuid4())

        # 1. Parse user query intent
        intent = IntentService.parse_query(message)

        # 2. Query MongoDB products collection dynamically
        matching_products = cls._query_products(intent)

        # If zero products found with strict filters, fallback to relaxed category or trending
        if not matching_products and intent.get("category"):
            relaxed_intent = {
                "category": intent["category"],
                "sort_preference": "rating",
            }
            matching_products = cls._query_products(relaxed_intent)

        if not matching_products:
            # General trending electronics
            matching_products = cls._query_products({"sort_preference": "rating"})

        # 3. Format product summaries
        recommended_summaries = [serialize_summary(p) for p in matching_products[:4]]

        # 4. Generate conversational response (LLM or Grounded Synthesizer)
        reply = cls._synthesize_response(message, intent, recommended_summaries)

        # 5. Generate dynamic follow-up prompt pills
        suggested_queries = cls._generate_suggestions(intent, recommended_summaries)

        return {
            "reply": reply,
            "recommended_products": recommended_summaries,
            "intent": intent,
            "suggested_queries": suggested_queries,
            "conversation_id": conv_id,
        }

    @classmethod
    def _query_products(cls, intent: Dict[str, Any], limit: int = 6) -> List[Dict[str, Any]]:
        """Queries MongoDB products dynamically based on intent constraints."""
        products_coll = get_products_collection()
        mongo_query: Dict[str, Any] = {"is_active": True}

        # Category constraint
        if intent.get("category"):
            mongo_query["category_id"] = intent["category"]

        # Brand constraint
        if intent.get("brand"):
            mongo_query["brand"] = {"$regex": f"^{re.escape(intent['brand'])}$", "$options": "i"}

        # Price range
        price_conditions: Dict[str, Any] = {}
        if intent.get("min_price") is not None:
            price_conditions["$gte"] = intent["min_price"]
        if intent.get("max_price") is not None:
            price_conditions["$lte"] = intent["max_price"]
        if price_conditions:
            mongo_query["price"] = price_conditions

        # Sorting
        sort_field = [("average_rating", -1), ("review_count", -1)]
        if intent.get("sort_preference") == "price_asc":
            sort_field = [("price", 1)]
        elif intent.get("sort_preference") == "price_desc":
            sort_field = [("price", -1)]

        cursor = products_coll.find(mongo_query).sort(sort_field).limit(limit)
        results = list(cursor)

        # If strict brand + category returned empty, search by keyword regex
        if not results and intent.get("search_keywords"):
            kw_regex = "|".join([re.escape(k) for k in intent["search_keywords"][:3]])
            keyword_query = {
                "is_active": True,
                "$or": [
                    {"title": {"$regex": kw_regex, "$options": "i"}},
                    {"description": {"$regex": kw_regex, "$options": "i"}},
                    {"brand": {"$regex": kw_regex, "$options": "i"}},
                ]
            }
            results = list(products_coll.find(keyword_query).sort(sort_field).limit(limit))

        return results

    @classmethod
    def _synthesize_response(
        cls,
        user_message: str,
        intent: Dict[str, Any],
        products: List[Dict[str, Any]]
    ) -> str:
        """
        Synthesizes an intelligent, helpful response grounded in the returned products.
        If LLM_API_KEY is configured, queries the Gemini/OpenAI API.
        Otherwise, uses an intelligent rule-based synthesizer with 100% dynamic MongoDB data.
        """
        api_key = settings.LLM_API_KEY or os.getenv("GEMINI_API_KEY")

        if api_key and settings.AI_PROVIDER != "MOCK":
            try:
                llm_reply = cls._call_gemini_api(api_key, user_message, products)
                if llm_reply:
                    return llm_reply
            except Exception as e:
                logger.warning(f"LLM API call failed, using grounded dynamic fallback: {e}")

        # Grounded Dynamic Synthesis
        count = len(products)
        category_name = (intent.get("category") or "electronics").replace("-", " ")
        brand_str = f" from {intent['brand']}" if intent.get("brand") else ""
        budget_str = ""
        if intent.get("max_price"):
            budget_str = f" under ₹{intent['max_price']:,.0f}"
        elif intent.get("min_price"):
            budget_str = f" above ₹{intent['min_price']:,.0f}"

        if count == 0:
            return (
                f"I searched our catalog for {category_name}{brand_str}{budget_str}, but couldn't find "
                f"an exact match in stock right now. Would you like to explore related options or adjust your price range?"
            )

        lines = [
            f"I found **{count}** top-rated **{category_name}** options{brand_str}{budget_str} that match what you're looking for:\n"
        ]

        for idx, p in enumerate(products, 1):
            specs_summary = " • ".join(p.get("key_specs", [])) or "Top performance in its class"
            price_str = f"₹{p['final_price']:,.2f}"
            discount_note = f" ({p['discount_percent']}% off)" if p.get("discount_percent", 0) > 0 else ""
            rating_str = f"★ {p['average_rating']:.1f} ({p['review_count']} reviews)"

            lines.append(
                f"**{idx}. {p['title']}** — {price_str}{discount_note}\n"
                f"   • Rating: {rating_str}\n"
                f"   • Highlights: {specs_summary}\n"
            )

        lines.append(
            "You can click on any card below to view detailed specifications, customer reviews, or add it directly to your shopping cart."
        )

        return "\n".join(lines)

    @classmethod
    def _call_gemini_api(cls, api_key: str, user_message: str, products: List[Dict[str, Any]]) -> Optional[str]:
        """Calls Gemini REST API using httpx with grounded product context."""
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"

        products_context = []
        for p in products:
            products_context.append(
                f"- Title: {p['title']}\n  Brand: {p['brand']}\n  Price: ₹{p['final_price']}\n  Rating: {p['average_rating']}/5\n  Specs: {', '.join(p.get('key_specs', []))}"
            )
        catalog_str = "\n".join(products_context)

        system_instruction = (
            "You are Nexora Assistant, an expert AI shopping advisor for an electronics marketplace. "
            "Help the user choose the right electronic product based on their needs, budget, and specs. "
            "Only recommend products from the provided catalog list below. Be concise, friendly, and highlight key specs."
        )

        prompt = f"{system_instruction}\n\nAvailable Products:\n{catalog_str}\n\nUser Question: {user_message}"

        payload = {
            "contents": [
                {
                    "parts": [{"text": prompt}]
                }
            ],
            "generationConfig": {
                "temperature": 0.4,
                "maxOutputTokens": 500,
            }
        }

        with httpx.Client(timeout=8.0) as client:
            resp = client.post(url, json=payload)
            if resp.status_code == 200:
                data = resp.json()
                candidates = data.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    if parts:
                        return parts[0].get("text", "").strip()
        return None

    @classmethod
    def _generate_suggestions(cls, intent: Dict[str, Any], products: List[Dict[str, Any]]) -> List[str]:
        """Generates dynamic follow-up prompt pills based on user intent."""
        suggestions = []
        cat = intent.get("category") or (products[0].get("category_id") if products else None)

        if cat == "laptops":
            suggestions = [
                "Laptops under ₹60,000",
                "Compare battery life",
                "Show Apple MacBooks",
                "Best for coding & multitasking",
            ]
        elif cat == "smartphones":
            suggestions = [
                "Phones under ₹30,000",
                "Best camera phones",
                "5G phones with fast charging",
                "Show Samsung Galaxy devices",
            ]
        elif cat == "headphones":
            suggestions = [
                "Active noise cancelling earbuds",
                "Headphones under ₹5,000",
                "Wireless with long battery",
                "Over-ear studio headphones",
            ]
        elif cat == "smartwatches":
            suggestions = [
                "Smartwatches under ₹5,000",
                "Fitness trackers with AMOLED",
                "Apple Watch alternatives",
            ]
        else:
            suggestions = [
                "Show top rated deals",
                "Electronics under ₹10,000",
                "Bestselling accessories",
                "Trending this week",
            ]

        return suggestions[:4]
