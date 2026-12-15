"""
Nexora Lightweight Python Async API Gateway Proxy.
Provides single-port reverse proxying for local development and unified microservice orchestration on Port 8000.
"""

import os
import time
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
import httpx
from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

# Load environment
base_dir = Path(__file__).resolve().parent.parent.parent
env_path = base_dir / ".env"
if env_path.exists():
    load_dotenv(env_path)
else:
    load_dotenv()

AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://localhost:5001")
PRODUCT_SERVICE_URL = os.getenv("PRODUCT_SERVICE_URL", "http://localhost:5002")
ORDER_SERVICE_URL = os.getenv("ORDER_SERVICE_URL", "http://localhost:5003")
AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", "http://localhost:5004")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")
GATEWAY_PORT = int(os.getenv("GATEWAY_PORT", 8000))

app = FastAPI(
    title="Nexora API Gateway",
    description="Unified API Gateway and Reverse Proxy routing client requests to the 4 independent microservices.",
    version="1.0.0",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def resolve_upstream(path: str) -> str:
    """Maps request paths to the respective backend microservice."""
    if path.startswith("/api/auth") or path.startswith("/api/users"):
        return AUTH_SERVICE_URL
    elif path.startswith("/api/products") or path.startswith("/api/categories"):
        return PRODUCT_SERVICE_URL
    elif path.startswith("/api/cart") or path.startswith("/api/wishlist") or path.startswith("/api/orders"):
        return ORDER_SERVICE_URL
    elif path.startswith("/api/ai"):
        return AI_SERVICE_URL
    else:
        return FRONTEND_URL


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Logs every incoming request with timestamp, route, status code, and latency."""
    start_time = time.time()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    response = await call_next(request)

    elapsed_ms = (time.time() - start_time) * 1000
    upstream = resolve_upstream(request.url.path)
    print(f"[{timestamp}] {request.method:<6} {request.url.path:<32} -> {response.status_code} ({elapsed_ms:6.1f}ms) -> {upstream}")
    return response


@app.get("/api/gateway/health", tags=["Health"])
@app.get("/health", tags=["Health"])
async def gateway_health():
    """Aggregates real-time health checks across all 4 microservices."""
    services = {
        "auth_service": f"{AUTH_SERVICE_URL}/api/auth/health",
        "product_service": f"{PRODUCT_SERVICE_URL}/api/products/health",
        "order_service": f"{ORDER_SERVICE_URL}/api/orders/health",
        "ai_service": f"{AI_SERVICE_URL}/api/ai/health",
    }

    results = {}
    async with httpx.AsyncClient(timeout=2.0) as client:
        for name, url in services.items():
            try:
                resp = await client.get(url)
                results[name] = "online" if resp.status_code == 200 else f"degraded ({resp.status_code})"
            except Exception:
                results[name] = "offline"

    all_online = all(status == "online" for status in results.values())
    return {
        "status": "healthy" if all_online else "partial",
        "gateway_port": GATEWAY_PORT,
        "services": results,
    }


@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"])
async def proxy_all(request: Request, path: str):
    """Asynchronously forwards HTTP requests to upstream microservices."""
    full_path = f"/{path}"
    upstream_base = resolve_upstream(full_path)
    target_url = f"{upstream_base}{full_path}"

    if request.url.query:
        target_url = f"{target_url}?{request.url.query}"

    # Copy request headers (filter out Host to prevent SNI/Host mismatch)
    headers = {
        k: v for k, v in request.headers.items()
        if k.lower() not in ["host", "content-length"]
    }

    body = await request.body()

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            upstream_resp = await client.request(
                method=request.method,
                url=target_url,
                headers=headers,
                content=body,
            )

            # Filter response headers
            excluded_headers = ["content-encoding", "content-length", "transfer-encoding", "connection"]
            resp_headers = {
                k: v for k, v in upstream_resp.headers.items()
                if k.lower() not in excluded_headers
            }

            return Response(
                content=upstream_resp.content,
                status_code=upstream_resp.status_code,
                headers=resp_headers,
                media_type=upstream_resp.headers.get("content-type"),
            )

    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail=f"Upstream service for '{full_path}' is unavailable at {upstream_base}. Ensure the target service is running.",
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Gateway forwarding error: {str(e)}",
        )


if __name__ == "__main__":
    import uvicorn
    from uvicorn.config import LOGGING_CONFIG

    # Include timestamps in Uvicorn terminal logs
    LOGGING_CONFIG["formatters"]["default"]["fmt"] = "%(asctime)s [%(levelname)s] %(message)s"
    LOGGING_CONFIG["formatters"]["default"]["datefmt"] = "%Y-%m-%d %H:%M:%S"
    LOGGING_CONFIG["formatters"]["access"]["fmt"] = "%(asctime)s [%(levelname)s] %(client_addr)s - \"%(request_line)s\" %(status_code)s"
    LOGGING_CONFIG["formatters"]["access"]["datefmt"] = "%Y-%m-%d %H:%M:%S"

    print(f" Starting Nexora API Gateway on Port {GATEWAY_PORT}...")
    uvicorn.run("main:app", host="0.0.0.0", port=GATEWAY_PORT, reload=True, log_config=LOGGING_CONFIG)
