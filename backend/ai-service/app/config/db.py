import logging
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from app.config.settings import settings

# Configure dnspython with public nameservers to prevent Windows DNS SRV lookup timeouts on Atlas
try:
    import dns.resolver
    dns.resolver.default_resolver = dns.resolver.Resolver(configure=False)
    dns.resolver.default_resolver.nameservers = ['8.8.8.8', '1.1.1.1', '8.8.4.4']
except Exception:
    pass

logger = logging.getLogger("ai_service.db")
logging.basicConfig(level=logging.INFO)

_client = None
_db = None


def get_mongo_client() -> MongoClient:
    global _client
    if _client is None:
        try:
            logger.info(f"Connecting to MongoDB at {settings.MONGO_URI}...")
            _client = MongoClient(
                settings.MONGO_URI,
                serverSelectionTimeoutMS=3000,
                maxPoolSize=20,
                minPoolSize=2,
            )
            _client.admin.command("ping")
            logger.info("MongoDB connection established successfully for AI Service.")
        except (ConnectionFailure, ServerSelectionTimeoutError) as err:
            logger.error(f"Failed to connect to MongoDB: {err}")
            raise err
    return _client


def get_db():
    global _db
    if _db is None:
        client = get_mongo_client()
        _db = client[settings.MONGO_DB_NAME]
    return _db


def get_products_collection():
    return get_db()["products"]


def get_categories_collection():
    return get_db()["categories"]


def get_orders_collection():
    return get_db()["orders"]


def get_reviews_collection():
    return get_db()["reviews"]


def get_users_collection():
    return get_db()["users"]

