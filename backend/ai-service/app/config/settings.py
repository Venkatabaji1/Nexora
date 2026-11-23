import os
from pathlib import Path
from dotenv import load_dotenv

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
    PORT: int = int(os.getenv("AI_SERVICE_PORT", 5004))

    # MongoDB
    MONGO_URI: str = os.getenv("MONGO_URI", "mongodb://localhost:27017/nexora_db")
    MONGO_DB_NAME: str = os.getenv("MONGO_DB_NAME", "nexora_db")

    # Redis
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", 6379))
    REDIS_DB: int = int(os.getenv("REDIS_DB", 0))

    # Internal Microservices
    PRODUCT_SERVICE_URL: str = os.getenv("PRODUCT_SERVICE_URL", "http://localhost:5002")

    # AI Configuration
    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "MOCK")
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gemini-1.5-flash")
    MAX_RECOMMENDATIONS: int = int(os.getenv("MAX_RECOMMENDATIONS", 5))

    # Security
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "nexora_super_secret_jwt_key_change_in_production_2026")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")


settings = Settings()
