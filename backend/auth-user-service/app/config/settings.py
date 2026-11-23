import os
from pathlib import Path
from dotenv import load_dotenv

# Load root or local .env file
base_dir = Path(__file__).resolve().parent.parent.parent
root_env = base_dir.parent.parent / ".env"
local_env = base_dir / ".env"

if local_env.exists():
    load_dotenv(local_env)
elif root_env.exists():
    load_dotenv(root_env)
else:
    load_dotenv()


class Settings:
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "Nexora")
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    PORT: int = int(os.getenv("AUTH_SERVICE_PORT", 5001))

    # MongoDB
    MONGO_URI: str = os.getenv("MONGO_URI", "mongodb://localhost:27017/nexora_db")
    MONGO_DB_NAME: str = os.getenv("MONGO_DB_NAME", "nexora_db")

    # Redis
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", 6379))
    REDIS_DB: int = int(os.getenv("REDIS_DB", 0))
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # Security
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "nexora_super_secret_jwt_key_change_in_production_2026")
    JWT_REFRESH_SECRET_KEY: str = os.getenv("JWT_REFRESH_SECRET_KEY", "nexora_refresh_token_secret_key_change_in_production_2026")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60))
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", 7))

    # Admin Initialization
    ADMIN_INIT_NAME: str = os.getenv("ADMIN_INIT_NAME", "Nexora SuperAdmin")
    ADMIN_INIT_EMAIL: str = os.getenv("ADMIN_INIT_EMAIL", "admin@nexora.com")
    ADMIN_INIT_PASSWORD: str = os.getenv("ADMIN_INIT_PASSWORD", "Admin@Nexora2026!")


settings = Settings()
