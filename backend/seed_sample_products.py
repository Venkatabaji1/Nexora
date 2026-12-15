"""
Nexora Electronics Catalog Seed Script.
Inserts dynamic sample electronic products across all 8 categories into MongoDB.
"""

import os
from pathlib import Path
from datetime import datetime, timezone
from dotenv import load_dotenv
from pymongo import MongoClient
from bson import ObjectId

# Configure dnspython with public nameservers to prevent Windows DNS SRV lookup timeouts on Atlas
try:
    import dns.resolver
    dns.resolver.default_resolver = dns.resolver.Resolver(configure=False)
    dns.resolver.default_resolver.nameservers = ['8.8.8.8', '1.1.1.1', '8.8.4.4']
except Exception:
    pass

# Load root .env
root_dir = Path(__file__).resolve().parent.parent
env_path = root_dir / ".env"
load_dotenv(env_path if env_path.exists() else None)

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/nexora_db")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "nexora_db")

SAMPLE_PRODUCTS = [
    {
        "title": "MacBook Pro 16 M3 Max",
        "slug": "macbook-pro-16-m3-max",
        "description": "Apple M3 Max chip with 16-core CPU and 40-core GPU, 48GB unified memory, 1TB SSD storage, and Liquid Retina XDR display.",
        "brand": "Apple",
        "category_id": "laptops",
        "price": 349900.0,
        "discount_percent": 6.0,
        "stock": 15,
        "images": [
            "https://images.unsplash.com/photo-1517336714731-489689fd1ca8",
            "https://images.unsplash.com/photo-1611186871348-b1ce696e52c9"
        ],
        "specifications": {
            "processor": "Apple M3 Max",
            "ram": "48GB Unified",
            "storage": "1TB NVMe SSD",
            "display": "16.2 inch Liquid Retina XDR 120Hz",
            "battery_life": "22 Hours"
        },
        "seller_name": "Apple Authorized Reseller",
        "average_rating": 4.9,
        "review_count": 42,
        "is_active": True,
    },
    {
        "title": "Sony WH-1000XM5 Wireless Headphones",
        "slug": "sony-wh-1000xm5-wireless-headphones",
        "description": "Industry-leading noise canceling with two processors and 8 microphones for unprecedented noise reduction and exceptional call quality.",
        "brand": "Sony",
        "category_id": "headphones",
        "price": 34990.0,
        "discount_percent": 15.0,
        "stock": 25,
        "images": [
            "https://images.unsplash.com/photo-1505740420928-5e560c06d30e",
            "https://images.unsplash.com/photo-1583394838336-acd977736f90"
        ],
        "specifications": {
            "type": "Over-Ear Wireless",
            "battery": "30 Hours with Fast Charging",
            "anc": "Dual Processor Auto ANC",
            "weight": "250g",
            "connectivity": "Bluetooth 5.2 / 3.5mm"
        },
        "seller_name": "Sony Official Hub",
        "average_rating": 4.8,
        "review_count": 89,
        "is_active": True,
    },
    {
        "title": "Samsung Galaxy S24 Ultra 5G",
        "slug": "samsung-galaxy-s24-ultra-5g",
        "description": "Snapdragon 8 Gen 3 for Galaxy, titanium frame, 200MP Quad Telephoto camera with Galaxy AI, and built-in S Pen.",
        "brand": "Samsung",
        "category_id": "smartphones",
        "price": 129999.0,
        "discount_percent": 8.0,
        "stock": 20,
        "images": [
            "https://images.unsplash.com/photo-1610945415295-d9bbf067e59c",
            "https://images.unsplash.com/photo-1598327105666-5b89351aff97"
        ],
        "specifications": {
            "processor": "Snapdragon 8 Gen 3",
            "ram": "12GB",
            "storage": "256GB",
            "camera": "200MP + 50MP + 12MP + 10MP",
            "battery": "5000 mAh"
        },
        "seller_name": "Samsung Prime Store",
        "average_rating": 4.7,
        "review_count": 64,
        "is_active": True,
    },
    {
        "title": "Apple Watch Ultra 2",
        "slug": "apple-watch-ultra-2",
        "description": "Rugged 49mm titanium case, precision dual-frequency GPS, up to 36 hours battery life, and ultra-bright 3000-nit display.",
        "brand": "Apple",
        "category_id": "smartwatches",
        "price": 89900.0,
        "discount_percent": 5.0,
        "stock": 10,
        "images": [
            "https://images.unsplash.com/photo-1523275335684-37898b6baf30",
            "https://images.unsplash.com/photo-1546868871-7041f2a55e12"
        ],
        "specifications": {
            "case": "49mm Aerospace Titanium",
            "display": "Always-On Retina 3000 nits",
            "water_resistance": "100m Dive Rated",
            "sensors": "ECG, Blood Oxygen, Depth Gauge"
        },
        "seller_name": "Apple Authorized Reseller",
        "average_rating": 4.9,
        "review_count": 31,
        "is_active": True,
    },
    {
        "title": "Keychron Q1 Pro Wireless Mechanical Keyboard",
        "slug": "keychron-q1-pro-wireless-mechanical-keyboard",
        "description": "75% full metal QMK/VIA custom mechanical keyboard with double-gasket design and CNC aluminum body.",
        "brand": "Keychron",
        "category_id": "keyboards-and-mice",
        "price": 19999.0,
        "discount_percent": 10.0,
        "stock": 18,
        "images": [
            "https://images.unsplash.com/photo-1587829741301-dc798b83add3",
            "https://images.unsplash.com/photo-1595225476474-87563907a212"
        ],
        "specifications": {
            "layout": "75% Compact",
            "switches": "K Pro Banana Tactile / Hot-swappable",
            "frame": "Full CNC Machined Aluminum",
            "connectivity": "Bluetooth 5.1 / Type-C Wired"
        },
        "seller_name": "Peripherals Pro",
        "average_rating": 4.8,
        "review_count": 27,
        "is_active": True,
    },
    {
        "title": "Logitech MX Master 3S Ergonomic Mouse",
        "slug": "logitech-mx-master-3s-ergonomic-mouse",
        "description": "Quiet clicks, 8K DPI any-surface tracking sensor, MagSpeed electromagnetic scroll wheel, and ergonomic thumb rest.",
        "brand": "Logitech",
        "category_id": "keyboards-and-mice",
        "price": 9995.0,
        "discount_percent": 12.0,
        "stock": 30,
        "images": [
            "https://images.unsplash.com/photo-1615663245857-ac93bb7c39e7"
        ],
        "specifications": {
            "sensor": "8000 DPI Darkfield Laser",
            "scrolling": "MagSpeed 1000 lines/sec",
            "battery": "70 Days on Full Charge",
            "weight": "141g"
        },
        "seller_name": "Logitech Official",
        "average_rating": 4.9,
        "review_count": 95,
        "is_active": True,
    },
    {
        "title": "Sony PlayStation 5 DualSense Edge Controller",
        "slug": "sony-playstation-5-dualsense-edge-controller",
        "description": "Pro-level ultra-customizable wireless controller with swappable stick modules, mappable back buttons, and adjustable trigger stops.",
        "brand": "Sony",
        "category_id": "gaming-accessories",
        "price": 18990.0,
        "discount_percent": 5.0,
        "stock": 14,
        "images": [
            "https://images.unsplash.com/photo-1606144042614-b2417e99c4e3",
            "https://images.unsplash.com/photo-1592840496694-26d035b52b48"
        ],
        "specifications": {
            "haptics": "Dynamic Dual Actuators",
            "triggers": "Adaptive Triggers with Locks",
            "modules": "Replaceable Thumbstick Units"
        },
        "seller_name": "Gaming World",
        "average_rating": 4.7,
        "review_count": 38,
        "is_active": True,
    },
    {
        "title": "NVIDIA GeForce RTX 4090 24GB Founders Edition",
        "slug": "nvidia-geforce-rtx-4090-24gb-founders-edition",
        "description": "The ultimate GeForce GPU powered by Ada Lovelace architecture, 24GB G6X memory, DLSS 3, and 3rd-gen ray tracing cores.",
        "brand": "Nvidia",
        "category_id": "computer-components",
        "price": 179900.0,
        "discount_percent": 0.0,
        "stock": 6,
        "images": [
            "https://images.unsplash.com/photo-1587202372775-e229f172b9d7",
            "https://images.unsplash.com/photo-1591799264318-7e6ef8ddb7ea"
        ],
        "specifications": {
            "cuda_cores": "16384",
            "vram": "24GB GDDR6X 384-bit",
            "boost_clock": "2.52 GHz",
            "power": "450W TDP / 850W PSU Recommended"
        },
        "seller_name": "Components Elite",
        "average_rating": 4.9,
        "review_count": 19,
        "is_active": True,
    },
    {
        "title": "Philips Hue Smart Lighting Starter Kit",
        "slug": "philips-hue-smart-lighting-starter-kit",
        "description": "Smart LED white and color ambiance starter kit with Hue Bridge, 3 E27 bulbs, and wireless dimmer switch.",
        "brand": "Philips",
        "category_id": "smart-home-devices",
        "price": 14999.0,
        "discount_percent": 18.0,
        "stock": 22,
        "images": [
            "https://images.unsplash.com/photo-1550009158-9ebf69173e03"
        ],
        "specifications": {
            "colors": "16 Million Colors",
            "ecosystem": "Apple HomeKit, Google Assistant, Alexa",
            "bridge": "Zigbee Hue Bridge Included"
        },
        "seller_name": "Smart Living Hub",
        "average_rating": 4.6,
        "review_count": 44,
        "is_active": True,
    }
]


def seed_products():
    print(f"Connecting to MongoDB at: {MONGO_URI}...")
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
        client.admin.command("ping")
        db = client[MONGO_DB_NAME]
        products_coll = db["products"]
        users_coll = db["users"]

        # Find or create a default seller ID
        seller = users_coll.find_one({"role": "seller"})
        seller_id = str(seller["_id"]) if seller else str(ObjectId())

        now = datetime.now(timezone.utc)
        inserted_count = 0

        for p in SAMPLE_PRODUCTS:
            existing = products_coll.find_one({"slug": p["slug"]})
            if not existing:
                doc = {
                    **p,
                    "seller_id": seller_id,
                    "created_at": now,
                    "updated_at": now,
                }
                products_coll.insert_one(doc)
                inserted_count += 1
                print(f"  ✓ Inserted: {p['title']}")
            else:
                print(f"  - Already exists: {p['title']}")

        print(f"\n✅ Seeding complete. {inserted_count} new electronic products added to '{MONGO_DB_NAME}.products'.")
    except Exception as e:
        print(f"❌ Failed to seed products: {e}")


if __name__ == "__main__":
    seed_products()
