"""
Query Intent & Feature Extraction Service for Nexora AI Assistant.
Parses natural language requests into structured MongoDB query parameters.
"""

import re
from typing import Dict, Any, List, Optional


CATEGORY_KEYWORDS = {
    "laptops": [
        "laptop", "laptops", "macbook", "notebook", "ultrabook", "thinkpad",
        "chromebook", "zenbook", "macbook air", "macbook pro"
    ],
    "smartphones": [
        "phone", "phones", "smartphone", "smartphones", "iphone", "android",
        "mobile", "galaxy", "pixel", "oneplus"
    ],
    "headphones": [
        "headphone", "headphones", "earbuds", "earbud", "earphones", "earphone",
        "headset", "airpods", "tws", "noise cancelling"
    ],
    "smartwatches": [
        "smartwatch", "smartwatches", "watch", "watches", "apple watch",
        "galaxy watch", "fitness band", "smart band"
    ],
    "keyboards-mice": [
        "keyboard", "keyboards", "mouse", "mice", "trackpad", "mechanical keyboard"
    ],
    "gaming-accessories": [
        "gaming", "controller", "gamepad", "joystick", "playstation", "xbox",
        "console", "gaming headset"
    ],
    "computer-components": [
        "gpu", "graphics card", "cpu", "processor", "ram", "motherboard",
        "ssd", "nvme", "power supply", "rtx", "radeon", "geforce", "ryzen", "core i7", "core i9"
    ],
    "smart-home": [
        "smart home", "alexa", "echo", "smart bulb", "security camera", "smart speaker",
        "nest", "smart plug"
    ]
}

KNOWN_BRANDS = [
    "Apple", "Samsung", "Sony", "Dell", "Lenovo", "Asus", "HP", "Logitech",
    "Bose", "Razer", "Intel", "AMD", "OnePlus", "Google", "Nothing", "Xiaomi",
    "Anker", "Corsair", "Sennheiser", "Keychron", "Nvidia", "Acer", "MSI", "JBL"
]

FEATURE_KEYWORDS = [
    "wireless", "bluetooth", "noise cancelling", "anc", "oled", "amoled",
    "4k", "fast charging", "mechanical", "rgb", "touchscreen", "battery",
    "lightweight", "5g", "waterproof", "backlit", "dolby", "120hz", "144hz",
    "16gb", "32gb", "8gb", "512gb", "1tb", "2tb"
]


class IntentService:

    @classmethod
    def parse_query(cls, query: str) -> Dict[str, Any]:
        """Extracts structured search constraints from natural language query."""
        clean_text = query.strip()
        lower_text = clean_text.lower()

        parsed: Dict[str, Any] = {
            "original_query": clean_text,
            "category": None,
            "brand": None,
            "min_price": None,
            "max_price": None,
            "features": [],
            "sort_preference": None,
            "search_keywords": [],
        }

        # 1. Category Detection
        for cat_slug, keywords in CATEGORY_KEYWORDS.items():
            for kw in keywords:
                # Word boundary match
                pattern = r"\b" + re.escape(kw) + r"\b"
                if re.search(pattern, lower_text):
                    parsed["category"] = cat_slug
                    break
            if parsed["category"]:
                break

        # 2. Brand Detection
        for brand in KNOWN_BRANDS:
            pattern = r"\b" + re.escape(brand.lower()) + r"\b"
            if re.search(pattern, lower_text):
                parsed["brand"] = brand
                break

        # 3. Budget / Price Range Extraction
        # Case A: "between X and Y" or "X to Y"
        range_match = re.search(r"(?:between|from)?\s*([0-9]+(?:\.[0-9]+)?)\s*(?:k|thousand|lakh|lakhs)?\s*(?:and|to|-)\s*([0-9]+(?:\.[0-9]+)?)\s*(k|thousand|lakh|lakhs)?", lower_text)
        if range_match:
            val1 = float(range_match.group(1))
            val2 = float(range_match.group(2))
            unit = range_match.group(3) or ""
            multiplier = 100000 if "lakh" in unit else (1000 if "k" in unit or "thousand" in unit else 1)
            
            # If val1 < 100 and no unit, could be "50 to 80k" -> apply multiplier to both
            if multiplier > 1 and val1 < 1000:
                val1 *= multiplier
            if multiplier > 1 and val2 < 1000:
                val2 *= multiplier

            parsed["min_price"] = min(val1, val2)
            parsed["max_price"] = max(val1, val2)

        # Case B: "under X", "below X", "less than X", "< X"
        if parsed["max_price"] is None:
            under_match = re.search(r"(?:under|below|less than|within|max|<=?)\s*(?:rs\.?|inr|₹)?\s*([0-9]+(?:\.[0-9]+)?)\s*(k|thousand|lakh|lakhs)?", lower_text)
            if under_match:
                val = float(under_match.group(1))
                unit = (under_match.group(2) or "").lower()
                multiplier = 100000 if "lakh" in unit else (1000 if "k" in unit or "thousand" in unit else 1)
                if val < 200 and multiplier == 1:
                    # e.g., "under 50k" without explicit k sometimes parsed
                    pass
                parsed["max_price"] = val * multiplier

        # Case C: "above X", "more than X", "> X"
        if parsed["min_price"] is None:
            above_match = re.search(r"(?:above|more than|over|>=?)\s*(?:rs\.?|inr|₹)?\s*([0-9]+(?:\.[0-9]+)?)\s*(k|thousand|lakh|lakhs)?", lower_text)
            if above_match:
                val = float(above_match.group(1))
                unit = (above_match.group(2) or "").lower()
                multiplier = 100000 if "lakh" in unit else (1000 if "k" in unit or "thousand" in unit else 1)
                parsed["min_price"] = val * multiplier

        # 4. Feature Extraction
        for feat in FEATURE_KEYWORDS:
            pattern = r"\b" + re.escape(feat) + r"\b"
            if re.search(pattern, lower_text):
                parsed["features"].append(feat)

        # 5. Sort Preference
        if any(w in lower_text for w in ["cheapest", "lowest price", "budget friendly", "affordable", "cheap"]):
            parsed["sort_preference"] = "price_asc"
        elif any(w in lower_text for w in ["premium", "expensive", "flagship", "high end"]):
            parsed["sort_preference"] = "price_desc"
        elif any(w in lower_text for w in ["best", "top rated", "highest rated", "most popular"]):
            parsed["sort_preference"] = "rating"
        else:
            parsed["sort_preference"] = "rating"

        # 6. Residual Search Keywords
        # Remove common filler words and preserve technical search tokens
        stop_words = {"i", "need", "want", "find", "show", "me", "looking", "for", "a", "an", "the",
                      "good", "great", "best", "some", "with", "and", "or", "under", "below", "price",
                      "rupees", "rs", "inr", "budget", "can", "you", "recommend", "please"}
        tokens = [w for w in re.findall(r"\b[a-zA-Z0-9_-]+\b", lower_text) if w not in stop_words]
        parsed["search_keywords"] = tokens

        return parsed
