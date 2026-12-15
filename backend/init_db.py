"""
Nexora Database & Redis Initialization Script
Ensures collections, indexes, initial categories, and bootstrap SuperAdmin account.
"""

import os
import sys
import socket
from pathlib import Path
from datetime import datetime, timezone
from dotenv import load_dotenv
import bcrypt
from pymongo import MongoClient, ASCENDING, DESCENDING, TEXT
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

# Configure dnspython with public nameservers to prevent Windows DNS SRV lookup timeouts on Atlas
try:
    import dns.resolver
    dns.resolver.default_resolver = dns.resolver.Resolver(configure=False)
    dns.resolver.default_resolver.nameservers = ['8.8.8.8', '1.1.1.1', '8.8.4.4']
except Exception:
    pass

# Load .env from root
root_dir = Path(__file__).resolve().parent.parent
env_path = root_dir / ".env"
load_dotenv(env_path if env_path.exists() else None)

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/nexora_db")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "nexora_db")
REDIS_HOST = os.getenv("REDIS_HOST", "127.0.0.1")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_DB = int(os.getenv("REDIS_DB", 0))

ADMIN_NAME = os.getenv("ADMIN_INIT_NAME", "Nexora SuperAdmin")
ADMIN_EMAIL = os.getenv("ADMIN_INIT_EMAIL", "admin@nexora.com")
ADMIN_PASSWORD = os.getenv("ADMIN_INIT_PASSWORD", "Admin@Nexora2026!")

# Categories requested for Smart Electronics Marketplace
ELECTRONIC_CATEGORIES = [
    {
        "name": "Smartphones",
        "slug": "smartphones",
        "icon": "Smartphone",
        "description": "Latest 5G smartphones, flagship devices, and accessories.",
    },
    {
        "name": "Laptops",
        "slug": "laptops",
        "icon": "Laptop",
        "description": "High-performance coding, gaming, ultrabooks, and creator laptops.",
    },
    {
        "name": "Headphones",
        "slug": "headphones",
        "icon": "Headphones",
        "description": "Wireless ANC headphones, audiophile headsets, and true wireless earbuds.",
    },
    {
        "name": "Smartwatches",
        "slug": "smartwatches",
        "icon": "Watch",
        "description": "Health trackers, cellular smartwatches, and fitness bands.",
    },
    {
        "name": "Keyboards and Mice",
        "slug": "keyboards-and-mice",
        "icon": "Keyboard",
        "description": "Mechanical keyboards, ergonomic mice, and productivity input gear.",
    },
    {
        "name": "Gaming Accessories",
        "slug": "gaming-accessories",
        "icon": "Gamepad2",
        "description": "Controllers, streaming gear, gaming chairs, and RGB pads.",
    },
    {
        "name": "Computer Components",
        "slug": "computer-components",
        "icon": "Cpu",
        "description": "CPUs, GPUs, motherboards, RAM, NVMe SSDs, and power supplies.",
    },
    {
        "name": "Smart Home Devices",
        "slug": "smart-home-devices",
        "icon": "Home",
        "description": "Smart speakers, security cameras, automated lighting, and hubs.",
    },
]


def init_database():
    print("=" * 65, flush=True)
    print("🚀 NEXORA — DATABASE & CACHE INITIALIZATION", flush=True)
    print("=" * 65, flush=True)

    # 1. Connect to MongoDB
    print(f"\n[1/4] Connecting to MongoDB ({MONGO_URI})...", flush=True)
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
        client.admin.command("ping")
        db = client[MONGO_DB_NAME]
        print(f"      ✅ Connected to MongoDB. Target Database: '{MONGO_DB_NAME}'", flush=True)
    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        print(f"      ❌ MongoDB Connection Failed: {e}", flush=True)
        print("\n[NOTE] Ensure MongoDB is running locally or in Docker.", flush=True)
        return False

    # 2. Setup Indexes across all collections
    print("\n[2/4] Creating Collection Indexes...", flush=True)

    # users
    users = db["users"]
    users.create_index([("email", ASCENDING)], unique=True, name="idx_users_email_unique")
    users.create_index([("role", ASCENDING)], name="idx_users_role")
    users.create_index([("is_approved", ASCENDING)], name="idx_users_is_approved")
    print("      ✅ 'users' indexes verified (email unique, role, is_approved).", flush=True)

    # products
    products = db["products"]
    products.create_index(
        [("title", TEXT), ("brand", TEXT), ("description", TEXT)],
        name="idx_products_text_search",
        weights={"title": 10, "brand": 5, "description": 1},
    )
    products.create_index([("category_id", ASCENDING)], name="idx_products_category")
    products.create_index([("price", ASCENDING)], name="idx_products_price")
    products.create_index([("seller_id", ASCENDING)], name="idx_products_seller")
    products.create_index([("is_active", ASCENDING)], name="idx_products_is_active")
    products.create_index([("average_rating", DESCENDING)], name="idx_products_rating")
    print("      ✅ 'products' indexes verified (full-text search, category, price, seller).", flush=True)

    # categories
    categories = db["categories"]
    categories.create_index([("slug", ASCENDING)], unique=True, name="idx_categories_slug_unique")
    print("      ✅ 'categories' indexes verified (slug unique).", flush=True)

    # carts & wishlists
    carts = db["carts"]
    carts.create_index([("user_id", ASCENDING)], unique=True, name="idx_carts_user_unique")
    wishlists = db["wishlists"]
    wishlists.create_index([("user_id", ASCENDING)], unique=True, name="idx_wishlists_user_unique")
    print("      ✅ 'carts' and 'wishlists' indexes verified (user_id unique).", flush=True)

    # orders
    orders = db["orders"]
    orders.create_index([("order_number", ASCENDING)], unique=True, name="idx_orders_number_unique")
    orders.create_index([("user_id", ASCENDING)], name="idx_orders_user")
    orders.create_index([("created_at", DESCENDING)], name="idx_orders_created_at")
    orders.create_index([("order_status", ASCENDING)], name="idx_orders_status")
    orders.create_index([("items.seller_id", ASCENDING)], name="idx_orders_seller_items")
    print("      ✅ 'orders' indexes verified (order_number unique, user, status).", flush=True)

    # reviews
    reviews = db["reviews"]
    reviews.create_index([("product_id", ASCENDING)], name="idx_reviews_product")
    reviews.create_index(
        [("product_id", ASCENDING), ("user_id", ASCENDING)],
        unique=True,
        name="idx_reviews_product_user_unique",
    )
    print("      ✅ 'reviews' indexes verified (product_id, compound user unique).", flush=True)

    # 3. Seed Electronics Categories & Bootstrap SuperAdmin
    print("\n[3/4] Seeding Initial Categories & SuperAdmin...", flush=True)

    for cat in ELECTRONIC_CATEGORIES:
        existing = categories.find_one({"slug": cat["slug"]})
        if not existing:
            cat_doc = {**cat, "created_at": datetime.now(timezone.utc)}
            categories.insert_one(cat_doc)
            print(f"      ➕ Seeded category: {cat['name']}", flush=True)
        else:
            print(f"      ℹ️ Category already exists: {cat['name']}", flush=True)

    # Bootstrap Admin
    existing_admin = users.find_one({"email": ADMIN_EMAIL})
    if not existing_admin:
        salt = bcrypt.gensalt(rounds=12)
        hashed_password = bcrypt.hashpw(ADMIN_PASSWORD.encode("utf-8"), salt).decode("utf-8")
        admin_doc = {
            "name": ADMIN_NAME,
            "email": ADMIN_EMAIL,
            "password_hash": hashed_password,
            "role": "admin",
            "is_approved": True,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
        }
        users.insert_one(admin_doc)
        print(f"      👑 SuperAdmin initialized: {ADMIN_EMAIL}", flush=True)
    else:
        print(f"      ℹ️ SuperAdmin already present: {ADMIN_EMAIL}", flush=True)

    # 4. Connect to Redis (fast socket probe)
    print(f"\n[4/4] Verifying Redis Connection ({REDIS_HOST}:{REDIS_PORT})...", flush=True)
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(0.5)
    is_open = False
    try:
        res = sock.connect_ex((REDIS_HOST, REDIS_PORT))
        if res == 0:
            is_open = True
    except Exception:
        pass
    finally:
        sock.close()

    if is_open:
        try:
            import redis
            r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, socket_timeout=1.0)
            r.ping()
            print("      ✅ Redis is reachable and responsive.", flush=True)
        except Exception as e:
            print(f"      ⚠️ Redis ping failed: {e}", flush=True)
    else:
        print(f"      ℹ️ Redis is not listening on {REDIS_HOST}:{REDIS_PORT}. Services will gracefully bypass caching.", flush=True)

    print("\n" + "=" * 65, flush=True)
    print("✨ DATABASE & REDIS INITIALIZATION COMPLETE", flush=True)
    print("=" * 65, flush=True)
    return True


if __name__ == "__main__":
    success = init_database()
    if not success:
        sys.exit(1)
