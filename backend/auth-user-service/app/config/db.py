import logging
from pymongo import MongoClient, ASCENDING
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from app.config.settings import settings

# Configure dnspython with public nameservers to prevent Windows DNS SRV lookup timeouts on Atlas
try:
    import dns.resolver
    dns.resolver.default_resolver = dns.resolver.Resolver(configure=False)
    dns.resolver.default_resolver.nameservers = ['8.8.8.8', '1.1.1.1', '8.8.4.4']
except Exception:
    pass

logger = logging.getLogger("auth_service.db")
logging.basicConfig(level=logging.INFO)

_client = None
_db = None


def get_mongo_client() -> MongoClient:
    """Singleton MongoDB Client instance with connection pooling."""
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
            # Verify server availability
            _client.admin.command("ping")
            logger.info("MongoDB connection established successfully.")
        except (ConnectionFailure, ServerSelectionTimeoutError) as err:
            logger.error(f"Failed to connect to MongoDB: {err}")
            raise err
    return _client


def get_db():
    """Retrieve database instance."""
    global _db
    if _db is None:
        client = get_mongo_client()
        _db = client[settings.MONGO_DB_NAME]
    return _db


def get_users_collection():
    """Returns the 'users' collection with ensured indexes."""
    db = get_db()
    users_coll = db["users"]
    return users_coll


def init_indexes():
    """Ensure indexes for users collection."""
    try:
        users = get_users_collection()
        users.create_index([("email", ASCENDING)], unique=True, name="idx_users_email_unique")
        users.create_index([("role", ASCENDING)], name="idx_users_role")
        users.create_index([("is_approved", ASCENDING)], name="idx_users_is_approved")
        logger.info("Users collection indexes verified.")
    except Exception as e:
        logger.warning(f"Could not initialize users collection indexes: {e}")
