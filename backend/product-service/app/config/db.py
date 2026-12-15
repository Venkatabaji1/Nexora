import logging
from pymongo import MongoClient, ASCENDING, DESCENDING, TEXT
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from app.config.settings import settings

# Configure dnspython with public nameservers to prevent Windows DNS SRV lookup timeouts on Atlas
try:
    import dns.resolver
    dns.resolver.default_resolver = dns.resolver.Resolver(configure=False)
    dns.resolver.default_resolver.nameservers = ['8.8.8.8', '1.1.1.1', '8.8.4.4']
except Exception:
    pass

logger = logging.getLogger("product_service.db")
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
            logger.info("MongoDB connection established successfully for Product Service.")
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


def get_reviews_collection():
    return get_db()["reviews"]


def init_indexes():
    """Ensure performance and search indexes for product-related collections."""
    try:
        products = get_products_collection()
        # Text search index for natural language and keyword search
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

        categories = get_categories_collection()
        categories.create_index([("slug", ASCENDING)], unique=True, name="idx_categories_slug_unique")

        reviews = get_reviews_collection()
        reviews.create_index([("product_id", ASCENDING)], name="idx_reviews_product")
        reviews.create_index(
            [("product_id", ASCENDING), ("user_id", ASCENDING)],
            unique=True,
            name="idx_reviews_product_user_unique",
        )
        logger.info("Product Service indexes initialized.")
    except Exception as e:
        logger.warning(f"Could not initialize Product Service indexes: {e}")
