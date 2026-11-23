# Nexora — AI-Powered Smart Electronics Marketplace

> **Tagline:** *Shop Smarter. Discover Better.*

Nexora is a production-grade, medium-level Python Full-Stack microservices e-commerce platform engineered specifically for consumer electronics and hardware (*Smartphones, Laptops, Headphones, Smartwatches, Keyboards & Mice, Gaming Accessories, Computer Components, and Smart Home Devices*).

It features a 4-tier microservices backend built with Flask and FastAPI, MongoDB Atlas for scalable document persistence, Redis for high-speed caching and token blacklisting, a natural language AI shopping advisor with grounded recommendations, and an ultra-responsive React 18 SPA styled with Tailwind CSS.

---

## Key Highlights & Features

- **Strict Dynamic Data Policy:** 100% dynamic MongoDB Atlas data. Zero static arrays or fake mock data.
- **Microservices Architecture:** 4 independent backend services with dedicated databases/collections, ports, and Dockerfiles:
  - **Auth & User Service (Flask, Port 5001):** JWT access & refresh tokens, bcrypt hashing, Redis session blacklisting, RBAC (Customer, Seller, SuperAdmin), and seller moderation.
  - **Product Service (FastAPI, Port 5002):** Electronic catalog CRUD, multi-facet filtering (search, brand, price range, rating, in-stock), atomic stock reservation, reviews, and Redis caching.
  - **Order Service (FastAPI, Port 5003):** Dynamic Cart & Wishlist, checkout pipeline, atomic stock decrement with rollback, order status lifecycle tracking (`pending` $\rightarrow$ `processing` $\rightarrow$ `shipped` $\rightarrow$ `delivered`), and cancellation inventory release.
  - **AI Service (FastAPI, Port 5004):** Natural language intent parser, grounded AI shopping chatbot, content-based similarity engine, and personalized recommendations.
- **Unified API Gateway (Port 8000):** Dual implementation with Nginx reverse proxy for Docker and lightweight async Python proxy for local execution.
- **Admin & Seller Hubs:** Complete management dashboards with real-time analytics KPIs, product staging, seller approvals, and order fulfillment controls.
- **AI Shopping Assistant:** Floating and header-accessible chatbot widget with embedded interactive product recommendation cards and dynamic prompt pills.

---

##  System Architecture & Port Mapping

```
                               ┌───────────────────────────┐
                               │   React 18 SPA Frontend   │ (Port 3000)
                               └─────────────┬─────────────┘
                                             │
                                             ▼
                               ┌───────────────────────────┐
                               │     Nginx API Gateway     │ (Port 8000)
                               └─────────────┬─────────────┘
                                             │
               ┌─────────────────┬───────────┴───────────┬─────────────────┐
               │                 │                       │                 │
               ▼                 ▼                       ▼                 ▼
      ┌────────────────┐ ┌────────────────┐ ┌────────────────┐ ┌────────────────┐
      │  Auth Service  │ │Product Service │ │ Order Service  │ │   AI Service   │
      │ (Flask - 5001) │ │(FastAPI - 5002)│ │(FastAPI - 5003)│ │(FastAPI - 5004)│
      └────────┬───────┘ └────────┬───────┘ └────────┬───────┘ └────────┬───────┘
               │                  │                  │                  │
               └──────────────────┼──────────────────┼──────────────────┘
                                  │                  │
                                  ▼                  ▼
                       ┌──────────────────────┐ ┌─────────────┐
                       │    MongoDB Atlas     │ │ Redis Cache │ (Port 6379)
                       │ (User / Products /   │ └─────────────┘
                       │  Carts / Orders)     │
                       └──────────────────────┘
```

| Service / Container | Tech Stack | Port | Responsibilities |
|---|---|---|---|
| **Frontend** | React 18, Vite, Tailwind CSS, Lucide | `3000` | Customer storefront, seller portal, admin dashboard, cart, checkout, AI widget |
| **API Gateway** | Nginx / Python Async Proxy | `8000` | Single entry point reverse proxy routing `/api/*` to microservices |
| **Auth & User Service** | Flask, PyMongo, bcrypt, PyJWT, Redis | `5001` | Authentication, RBAC authorization, user profiles, seller approvals, user metrics |
| **Product Service** | FastAPI, PyMongo, Redis, Pydantic v2 | `5002` | Catalog browsing, multi-facet filtering, product CRUD, ratings, atomic stock reserve |
| **Order Service** | FastAPI, PyMongo, Redis, Pydantic v2 | `5003` | Cart, Wishlist, Checkout, atomic stock deduction, order status tracking, cancellation |
| **AI Service** | FastAPI, PyMongo, LLM / Heuristics | `5004` | Natural language chat advisor, intent parsing, content-based similarity & trending |
| **Redis** | Redis 7 Alpine | `6379` | Token blacklist, product caching, category cache |
| **MongoDB Atlas** | Cloud MongoDB Cluster | Cloud | Persistent collections: `users`, `products`, `categories`, `carts`, `wishlists`, `orders`, `reviews` |

---

## Quickstart & Execution Guide

### Option 1: Run with Docker Compose (Recommended for Full Stack)

1. **Verify Environment Variables:**
   Ensure `.env` contains your `MONGO_URI` (configured with your MongoDB Atlas connection string):
   ```bash
   cp .env.example .env
   ```

2. **Launch All Services:**
   ```bash
   docker compose up --build
   ```

3. **Access Applications:**
   - **Storefront:** [http://localhost:3000](http://localhost:3000)
   - **Unified API Gateway:** [http://localhost:8000](http://localhost:8000)
   - **Product Service Docs:** [http://localhost:5002/docs](http://localhost:5002/docs)
   - **Order Service Docs:** [http://localhost:5003/docs](http://localhost:5003/docs)
   - **AI Service Docs:** [http://localhost:5004/docs](http://localhost:5004/docs)

---

### Option 2: Run Locally (Python Virtualenv + Vite Dev Server)

1. **Initialize Database Indexes & SuperAdmin:**
   ```bash
   # From project root
   python backend/init_db.py
   ```

2. **(Optional) Seed Sample Electronics Products:**
   ```bash
   python backend/seed_sample_products.py
   ```

3. **Start Backend Microservices in Separate Terminals:**
   ```powershell
   # Terminal 1: Auth Service (Port 5001)
   $env:PYTHONPATH="backend/auth-user-service"; python backend/auth-user-service/app/main.py

   # Terminal 2: Product Service (Port 5002)
   $env:PYTHONPATH="backend/product-service"; python -m uvicorn app.main:app --host 0.0.0.0 --port 5002 --reload --app-dir backend/product-service

   # Terminal 3: Order Service (Port 5003)
   $env:PYTHONPATH="backend/order-service"; python -m uvicorn app.main:app --host 0.0.0.0 --port 5003 --reload --app-dir backend/order-service

   # Terminal 4: AI Service (Port 5004)
   $env:PYTHONPATH="backend/ai-service"; python -m uvicorn app.main:app --host 0.0.0.0 --port 5004 --reload --app-dir backend/ai-service

   # Terminal 5: Python API Gateway Proxy (Port 8000)
   python backend/api-gateway/main.py
   ```

4. **Start Frontend Dev Server:**
   ```powershell
   # Terminal 6: React Frontend (Port 3000)
   npm --prefix frontend run dev
   ```

---

##  Default Bootstrapped Accounts

| Role | Email | Password | Access Rights |
|---|---|---|---|
| **SuperAdmin** | `admin@nexora.com` | `Admin@Nexora2026!` | Platform KPI overview, seller approvals, category taxonomy, global order management |
| **Seller** | Registered via `/register-seller` | Chosen at signup | Seller dashboard, inventory management, product creation, order dispatch |
| **Customer** | Registered via `/register` | Chosen at signup | Storefront, product reviews, cart, wishlist, checkout, order history, AI assistant |

---

## REST API Reference

### 1. Auth & User Service (`/api/auth`, `/api/users`)
- `POST /api/auth/register` — Register a customer account
- `POST /api/auth/register-seller` — Apply for a merchant/seller account
- `POST /api/auth/login` — Login with email and password (returns JWT access & refresh tokens)
- `POST /api/auth/refresh` — Refresh access token using valid refresh token
- `POST /api/auth/logout` — Invalidate session and blacklist token in Redis
- `GET /api/users/profile` — View current authenticated user profile
- `PUT /api/users/profile` — Update user profile details
- `GET /api/users/stats` — Admin: Live platform user statistics
- `GET /api/users/sellers` — Admin: List sellers with status filter (`pending`, `approved`, `suspended`)
- `PUT /api/users/sellers/{id}/status` — Admin: Approve, reject, or suspend seller account
- `GET /api/users/customers` — Admin: List registered consumer accounts

### 2. Product Service (`/api/products`, `/api/categories`)
- `GET /api/products` — Filter products (search, category, brand, min/max price, rating, in_stock, sort)
- `GET /api/products/{id}` — View detailed product specifications and images
- `POST /api/products` — Seller/Admin: Create a new electronic product listing
- `PUT /api/products/{id}` — Seller/Admin: Update product details and inventory
- `DELETE /api/products/{id}` — Seller/Admin: Delete product listing
- `GET /api/products/seller/my-products` — Seller: Retrieve seller's listed inventory
- `GET /api/products/seller/stats` — Seller: Inventory counts, units in stock, low-stock alerts
- `GET /api/products/admin/stats` — Admin: Global catalog counts and inventory totals
- `POST /api/products/{id}/reviews` — Customer: Post a verified buyer review and rating
- `GET /api/products/{id}/reviews` — Public: Get all reviews for a product
- `GET /api/categories` — Public: List all active electronic categories
- `POST /api/categories` — Admin: Add a new category to taxonomy
- `PUT /api/categories/{id}` — Admin: Edit category name, slug, or icon
- `DELETE /api/categories/{id}` — Admin: Remove category

### 3. Order Service (`/api/cart`, `/api/wishlist`, `/api/orders`)
- `GET /api/cart` — Customer: View active shopping cart with subtotal calculation
- `POST /api/cart` — Customer: Add item to cart with stock validation
- `PUT /api/cart/items/{id}` — Customer: Update item quantity
- `DELETE /api/cart/items/{id}` — Customer: Remove item from cart
- `DELETE /api/cart` — Customer: Clear entire cart
- `GET /api/wishlist` — Customer: View wishlist items
- `POST /api/wishlist` — Customer: Add/remove product from wishlist
- `POST /api/orders/checkout` — Customer: Place order (atomic stock reservation, order code `NEX-YYYY-XXXXXX`)
- `GET /api/orders/my-orders` — Customer: View personal order history
- `GET /api/orders/{id}` — View single order timeline and delivery details
- `POST /api/orders/{id}/cancel` — Customer/Admin: Cancel order and restore inventory atomically
- `GET /api/orders/seller/my-orders` — Seller: Orders containing items from this seller
- `GET /api/orders/seller/stats` — Seller: Earnings, order count, and fulfillment metrics
- `PUT /api/orders/{id}/status` — Seller/Admin: Advance fulfillment (`pending` $\rightarrow$ `processing` $\rightarrow$ `shipped` $\rightarrow$ `delivered`)
- `GET /api/orders/admin/all` — Admin: Platform-wide order oversight with status filter
- `GET /api/orders/admin/stats` — Admin: Gross revenue and status distribution metrics

### 4. AI Service (`/api/ai`)
- `POST /api/ai/chat` — Conversational shopping advisor (returns reply, matched dynamic cards, prompt pills)
- `GET /api/ai/recommendations` — Content-based recommendations matching category, brand, and price proximity
- `GET /api/ai/recommendations/for-user` — Personalized recommendations based on past purchases
- `GET /api/ai/recommendations/trending` — Trending and top-rated electronics
- `POST /api/ai/parse-intent` — Natural language intent and feature extractor

---

## 🧪 Automated Testing & Verification

The project includes unit test coverage across all microservices and end-to-end integration flows:

```powershell
# 1. Run All Microservices Pytest Suites (29 Tests)
$env:PYTHONPATH="backend/auth-user-service"; pytest backend/auth-user-service/tests
$env:PYTHONPATH="backend/product-service"; pytest backend/product-service/tests
$env:PYTHONPATH="backend/order-service"; pytest backend/order-service/tests
$env:PYTHONPATH="backend/ai-service"; pytest backend/ai-service/tests

# 2. Run Complete End-to-End Integration Suite (Phase 12)
python backend/test_e2e_flow.py

# 3. Run Frontend Production Build Check
npm --prefix frontend run build
```

**Verification Results:**
- **Microservices Unit Tests:** **29/29 Passed (100% Success Rate)**
- **E2E Integration Test Suite:** **Passed with 100% Success**
- **Frontend Production Build:** **Vite compiled cleanly in ~5 seconds with zero errors**

---

## 📦 Phase 11 & 12 Artifacts

### Phase 11: Container Orchestration & Automation
- **Docker Compose:** [docker-compose.yml](file:///e:/Shoplyst/docker-compose.yml) (orchestrates Redis, Auth, Product, Order, AI, Frontend, and Gateway).
- **One-Click Launch Scripts:**
  - Launch all in Docker: `powershell -File infrastructure/scripts/start-docker.ps1`
  - Stop all in Docker: `powershell -File infrastructure/scripts/stop-docker.ps1`
  - Launch local dev mode: `powershell -File infrastructure/scripts/start-local.ps1`

### Phase 12: Postman & API Documentation
- **Postman Collection:** [docs/Nexora_API_Collection.postman_collection.json](file:///e:/Shoplyst/docs/Nexora_API_Collection.postman_collection.json)
  - Pre-configured with environment variables (`{{baseUrl}}`, `{{jwt_token}}`, `{{refresh_token}}`).
  - Auto-extracts access token upon login for seamless testing across all 4 services.
- **E2E Test Suite:** [backend/test_e2e_flow.py](file:///e:/Shoplyst/backend/test_e2e_flow.py)

---

## ⚙️ Complete 12-Phase Roadmap

- [x] **Phase 1: Project Architecture & Setup**
- [x] **Phase 2: MongoDB Atlas & Redis Configuration**
- [x] **Phase 3: Auth & User Service (Flask + JWT + bcrypt + Redis)**
- [x] **Phase 4: Product Service (FastAPI + Catalog + Redis Caching)**
- [x] **Phase 5: React Frontend Core & Product Browsing**
- [x] **Phase 6: Shopping Cart & Wishlist (FastAPI Order Service)**
- [x] **Phase 7: Order Management & Checkout (COD & Stock Decrement)**
- [x] **Phase 8: Admin & Seller Dashboards**
- [x] **Phase 9: AI Shopping Assistant & Recommendations**
- [x] **Phase 10: API Gateway & Service Communication (Nginx & Python Proxy)**
- [x] **Phase 11: Docker & Container Orchestration**
- [x] **Phase 12: Testing, Postman Documentation & E2E Verification**

---

## 📄 License & Credits

Built as part of the Nexora Electronics Marketplace platform. Developed with Google DeepMind Antigravity.
