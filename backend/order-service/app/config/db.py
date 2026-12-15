import logging
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from app.config.settings import settings

# Configure dnspython with public nameservers to prevent Windows DNS SRV lookup timeouts on Atlas
try:
    import dns.resolver
    dns.resolver.default_resolver = dns.resolver.Resolver(configure=False)
    dns.resolver.default_resolver.nameservers = ['8.8.8.8', '1.1.1.1', '8.8.4.4']
except Exception:
    pass

logger = logging.getLogger("order_service.db")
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
                maxPoolSize=50,
                minPoolSize=5,
            )
            _client.admin.command("ping")
            logger.info("MongoDB connection established successfully for Order Service.")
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


def get_carts_collection():
    return get_db()["carts"]


def get_wishlists_collection():
    return get_db()["wishlists"]


def get_orders_collection():
    return get_db()["orders"]


def init_indexes():
    """Ensure indexes for carts, wishlists, and orders."""
    try:
        carts = get_carts_collection()
        carts.create_index([("user_id", ASCENDING)], unique=True, name="idx_carts_user_unique")

        wishlists = get_wishlists_collection()
        wishlists.create_index([("user_id", ASCENDING)], unique=True, name="idx_wishlists_user_unique")

        orders = get_orders_collection()
        orders.create_index([("order_number", ASCENDING)], unique=True, name="idx_orders_number_unique")
        orders.create_index([("user_id", ASCENDING)], name="idx_orders_user")
        orders.create_index([("created_at", DESCENDING)], name="idx_orders_created_at")
        orders.create_index([("order_status", ASCENDING)], name="idx_orders_status")
        orders.create_index([("items.seller_id", ASCENDING)], name="idx_orders_seller_items")
        logger.info("Order Service indexes initialized.")
    except Exception as e:
        logger.warning(f"Could not initialize Order Service indexes: {e}")
