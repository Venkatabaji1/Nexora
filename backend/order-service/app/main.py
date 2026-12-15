"""
FastAPI Application Entry Point for Nexora Order, Cart & Wishlist Service.
"""

import sys
from pathlib import Path

# Ensure service root directory is in sys.path so 'app' is always resolvable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config.settings import settings
from app.routes.cart_routes import router as cart_router
from app.routes.wishlist_routes import router as wishlist_router
from app.routes.order_routes import router as order_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not os.getenv("TESTING"):
        try:
            from app.config.db import init_indexes
            init_indexes()
        except Exception as e:
            print(f"Order Service index initialization warning: {e}")
    yield


app = FastAPI(
    title="Nexora Order & Cart Service",
    description="High-performance async FastAPI microservice for shopping cart, customer wishlist, checkout, and order lifecycle management.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Routers
app.include_router(cart_router)
app.include_router(wishlist_router)
app.include_router(order_router)


@app.get("/api/cart/health", tags=["Health"])
@app.get("/api/orders/health", tags=["Health"])
def health_check():
    return {"status": "healthy", "service": "order-service"}


@app.get("/", tags=["Root"])
def root():
    return {
        "service": "Nexora Order & Cart Service",
        "version": "1.0.0",
        "status": "online",
        "docs": "/docs",
    }


if __name__ == "__main__":
    import uvicorn
    from uvicorn.config import LOGGING_CONFIG

    LOGGING_CONFIG["formatters"]["default"]["fmt"] = "%(asctime)s [%(levelname)s] %(message)s"
    LOGGING_CONFIG["formatters"]["default"]["datefmt"] = "%Y-%m-%d %H:%M:%S"
    LOGGING_CONFIG["formatters"]["access"]["fmt"] = "%(asctime)s [%(levelname)s] %(client_addr)s - \"%(request_line)s\" %(status_code)s"
    LOGGING_CONFIG["formatters"]["access"]["datefmt"] = "%Y-%m-%d %H:%M:%S"

    port = int(os.getenv("ORDER_SERVICE_PORT", 5003))
    print(f"🚀 Nexora Order Service running on http://localhost:{port}")
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True, log_config=LOGGING_CONFIG)
