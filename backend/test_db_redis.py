"""
Nexora Database & Redis Connectivity Verification Diagnostic
Run this script to test your MongoDB and Redis configurations.
"""

import os
import sys
import socket
from pathlib import Path
from dotenv import load_dotenv

# Load root .env
root_dir = Path(__file__).resolve().parent.parent
env_path = root_dir / ".env"
load_dotenv(env_path if env_path.exists() else None)

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/nexora_db")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "nexora_db")
REDIS_HOST = os.getenv("REDIS_HOST", "127.0.0.1")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_DB = int(os.getenv("REDIS_DB", 0))


def run_diagnostics():
    print("=" * 65, flush=True)
    print("🔍 NEXORA — DATABASE & CACHE DIAGNOSTIC SUITE", flush=True)
    print("=" * 65, flush=True)

    # 1. Test MongoDB
    print(f"\n[Test 1] Testing MongoDB at: {MONGO_URI}", flush=True)
    mongo_ok = False
    try:
        from pymongo import MongoClient

        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
        client.admin.command("ping")
        db = client[MONGO_DB_NAME]
        print(f"  ✅ MongoDB ping succeeded!", flush=True)
        print(f"  Database: '{MONGO_DB_NAME}'", flush=True)

        collections = db.list_collection_names()
        print(f"  Existing Collections ({len(collections)}): {collections}", flush=True)

        for col_name in ["users", "products", "categories", "carts", "wishlists", "orders", "reviews"]:
            if col_name in collections:
                count = db[col_name].count_documents({})
                indexes = list(db[col_name].list_indexes())
                idx_names = [idx["name"] for idx in indexes]
                print(f"    - {col_name:12}: {count:3} docs | Indexes: {idx_names}", flush=True)
            else:
                print(f"    - {col_name:12}: (Collection not yet created)", flush=True)

        mongo_ok = True
    except Exception as e:
        print(f"  ❌ MongoDB Connection Failed: {e}", flush=True)
        print("  Troubleshooting tip:", flush=True)
        print("    - Verify MongoDB server is running: 'net start MongoDB' or docker container.", flush=True)
        print(f"    - Check MONGO_URI in .env (current: {MONGO_URI})", flush=True)

    # 2. Test Redis
    print(f"\n[Test 2] Testing Redis at: {REDIS_HOST}:{REDIS_PORT} (DB {REDIS_DB})", flush=True)
    redis_ok = False

    # Quick socket probe to prevent hanging if Redis port is closed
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

    if not is_open:
        print(f"  ⚠️ Redis port {REDIS_PORT} is not listening on {REDIS_HOST}.", flush=True)
        print("  ℹ️ Application will run in graceful fallback mode (in-memory/direct DB).", flush=True)
    else:
        try:
            import redis

            r = redis.Redis(
                host=REDIS_HOST,
                port=REDIS_PORT,
                db=REDIS_DB,
                socket_timeout=1.0,
                decode_responses=True,
            )
            r.ping()
            print("  ✅ Redis ping succeeded!", flush=True)

            test_key = "nexora:diagnostic:test_key"
            test_val = "healthy_2026"
            r.setex(test_key, 10, test_val)
            read_val = r.get(test_key)
            r.delete(test_key)

            if read_val == test_val:
                print("  ✅ Redis Read/Write/Delete verification succeeded!", flush=True)
                redis_ok = True
            else:
                print("  ⚠️ Redis Read/Write mismatch.", flush=True)
        except Exception as e:
            print(f"  ⚠️ Redis Connection Failed: {e}", flush=True)

    print("\n" + "=" * 65, flush=True)
    print("📊 DIAGNOSTIC SUMMARY", flush=True)
    print(f"  MongoDB Status: {'✅ ONLINE' if mongo_ok else '❌ OFFLINE'}", flush=True)
    print(f"  Redis Status:   {'✅ ONLINE' if redis_ok else '⚠️ OFFLINE (degraded mode)'}", flush=True)
    print("=" * 65, flush=True)

    return mongo_ok


if __name__ == "__main__":
    run_diagnostics()
