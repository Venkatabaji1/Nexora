"""
FastAPI Application Entry Point for Nexora Product Service.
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
from app.routes.product_routes import router as product_router
from app.routes.category_routes import router as category_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: ensure MongoDB collection indexes if not in testing mode
    if not os.getenv("TESTING"):
        try:
            from app.config.db import init_indexes
            init_indexes()
        except Exception as e:
            print(f"Index initialization warning: {e}")
    yield


app = FastAPI(
    title="Nexora Product Service",
    description="High-performance async FastAPI microservice for electronic products, categories, search, inventory, and reviews.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Routers
app.include_router(product_router)
app.include_router(category_router)


@app.get("/api/products/health", tags=["Health"])
def health_check():
    return {"status": "healthy", "service": "product-service"}


@app.get("/", tags=["Root"])
def root():
    return {
        "service": "Nexora Product Service",
        "version": "1.0.0",
        "status": "online",
        "docs": "/docs",
    }


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PRODUCT_SERVICE_PORT", 5002))
    print(f"🚀 Nexora Product Service running on http://localhost:{port}")
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True)
