# NEXORA — SYSTEM ARCHITECTURE SPECIFICATION
**Tagline:** Shop Smarter. Discover Better.  
**Domain:** AI-Powered Smart Electronics Marketplace  

---

## 1. Executive Architecture Overview

Nexora is designed as a **modular microservices architecture** that balances enterprise-grade patterns with low operational complexity. The system decouples domain concerns into four backend microservices, a lightweight API Gateway / Reverse Proxy, a high-performance React Single Page Application (SPA), a MongoDB persistence layer, and a Redis in-memory caching and session store.

```
                          ┌────────────────────────┐
                          │   React.js Frontend    │
                          │   (Tailwind CSS, SPA)  │
                          │       Port: 3000       │
                          └───────────┬────────────┘
                                      │ HTTP Requests
                                      ▼
                          ┌────────────────────────┐
                          │   Nginx API Gateway    │
                          │       Port: 8000       │
                          └───────────┬────────────┘
         ┌────────────────────────────┼────────────────────────────┬────────────────────────────┐
         │ /api/auth, /api/users      │ /api/products, /categories │ /api/cart, /api/orders     │ /api/ai
         ▼                            ▼                            ▼                            ▼
┌───────────────────┐        ┌───────────────────┐        ┌───────────────────┐        ┌───────────────────┐
│ Auth & User Svc   │        │  Product Service  │        │   Order Service   │        │    AI Service     │
│   (Flask REST)    │        │ (FastAPI Async)   │        │  (FastAPI Async)  │        │  (FastAPI Async)  │
│    Port: 5001     │        │    Port: 5002     │        │    Port: 5003     │        │    Port: 5004     │
└─────────┬─────────┘        └─────────┬─────────┘        └─────────┬─────────┘        └─────────┬─────────┘
          │                            │                            │                            │
          │                            │                            │                            │ (HTTP calls to Product)
          │                            │                            └────────────┬───────────────┘
          │                            │                                         │
          ▼                            ▼                                         ▼
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                       Data & Caching Tier                                        │
│                                                                                                  │
│   ┌──────────────────────────────────────────────┐  ┌────────────────────────────────────────┐   │
│   │               MongoDB 7.0                    │  │               Redis 7.2                │   │
│   │ Collections:                                 │  │ Caching & Sessions:                    │   │
│   │  - users                                     │  │  - Active JWT sessions & Blacklist     │   │
│   │  - products, categories, reviews             │  │  - Product & Catalog Caching           │   │
│   │  - carts, wishlists, orders                  │  │  - Cache Invalidation on Mutations     │   │
│   └──────────────────────────────────────────────┘  └────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Microservice Breakdown & Responsibilities

| Service | Technology | Port | Core Responsibilities |
| :--- | :--- | :--- | :--- |
| **API Gateway** | Nginx Reverse Proxy | `8000` | Unified frontend entrypoint, SSL termination, reverse proxy routing, centralized CORS header management. |
| **Auth & User Service** | Python Flask, PyMongo, bcrypt, PyJWT | `5001` | Customer & Seller registration, JWT issuance/refresh, bcrypt hashing, profile management, admin approval of sellers, Redis session management. |
| **Product Service** | Python FastAPI (ASGI), PyMongo | `5002` | Electronics catalog CRUD, image uploads, search (full-text/regex), category filtering, price sorting, specification schemas, stock reads, review/ratings aggregation, Redis read-through caching. |
| **Order Service** | Python FastAPI (ASGI), PyMongo | `5003` | User-scoped Cart and Wishlist operations, totals/discount calculations, atomic inventory reservation, order placement, order history, status lifecycle (Pending, Processing, Shipped, Delivered, Cancelled). |
| **AI Service** | Python FastAPI, LLM API + Content Filtering | `5004` | Natural-language conversational shopping assistant grounded in MongoDB product catalog, budget-based filtering, spec comparison, and content-based recommendation algorithms (TF-IDF/attribute matching). |
| **Frontend** | React 18, React Router v6, Tailwind CSS | `3000` | Modern responsive UI for Customer, Seller, and Admin roles. Real-time cart state, rich filters, interactive chatbot modal, dynamic dashboards, and charts. |

---

## 3. Communication Patterns

1. **Client-to-Service Communication:**
   - The React client only communicates with `http://localhost:8000/api/*`.
   - The Gateway transparently strips or rewrites URL paths and forwards traffic to the corresponding microservice.
   
2. **Inter-Service Communication:**
   - **Order Service -> Product Service:** Validates live product prices and atomically decrements inventory during checkout via internal HTTP REST (`http://product-service:5002/api/products/{id}/reserve-stock`).
   - **AI Service -> Product Service:** Dynamically queries product listings, filters by budget and category, and formats live product cards for chatbot answers via internal HTTP REST (`http://product-service:5002/api/products`).
   - **Order Service -> Auth Service (Optional/Token Validation):** Decentralized JWT verification using a shared JWT Secret Key or session verification via Redis.

---

## 4. Database & Caching Architecture

### MongoDB (Database: `nexora_db`)
Each collection is logically partitioned by service boundary to preserve microservices isolation:
- **`users`** (Auth Service): `_id`, `name`, `email`, `password_hash`, `role` (`customer` | `seller` | `admin`), `is_approved`, `seller_profile`, `created_at`, `updated_at`.
- **`products`** (Product Service): `_id`, `title`, `slug`, `description`, `brand`, `category_id`, `price`, `discount_percent`, `stock`, `images`, `specifications` (dict), `seller_id`, `average_rating`, `review_count`, `is_active`.
- **`categories`** (Product Service): `_id`, `name`, `slug`, `icon`, `description`.
- **`reviews`** (Product Service): `_id`, `product_id`, `user_id`, `user_name`, `rating`, `comment`, `created_at`.
- **`carts`** (Order Service): `_id`, `user_id`, `items`: `[{ product_id, quantity, unit_price }]`, `updated_at`.
- **`wishlists`** (Order Service): `_id`, `user_id`, `product_ids`: `[...]`, `updated_at`.
- **`orders`** (Order Service): `_id`, `order_number`, `user_id`, `items`, `shipping_address`, `payment_method` (`COD`), `subtotal`, `tax`, `total_amount`, `order_status`, `payment_status`, `created_at`.

### Redis (Port `6379`)
- **Session Tokens & Blacklist:** `session:{user_id}` and `blacklist:{jti}` with TTL matching token expiration for immediate invalidation on logout.
- **Product Catalog Cache:** `cache:products:featured`, `cache:product:{id}`, `cache:categories`.
- **Cache Invalidation:** When a seller or admin updates/deletes a product, keys matching `cache:product:{id}` and `cache:products:*` are deleted immediately.

---

## 5. Security & Authentication Model

- **Passwords:** Hashed with `bcrypt` with salt rounds = 12.
- **Tokens:** Double-token system:
  - Short-lived Access Token (`JWT`, 60 minutes) containing `sub` (User ID), `role`, `email`, and `jti`.
  - Long-lived Refresh Token (`JWT`, 7 days) stored securely to regenerate access tokens.
- **Role-Based Access Control (RBAC):**
  - **Admin:** Complete access to all entities, user moderation, seller approval, platform analytics.
  - **Seller:** Access restricted to products and orders tagged with their own `seller_id`. Must be `is_approved: true`.
  - **Customer:** Access restricted to their own carts, orders, reviews, and wishlist.

---

## 6. AI Subsystem Architecture

1. **AI Shopping Assistant:**
   - Accepts free-form natural language query from customer.
   - Extracts semantic filters: category, budget ceiling (e.g. ₹70,000), brand, specs (RAM, CPU, GPU).
   - Queries Product Service catalog for verified matching products.
   - Passes catalog candidates into the LLM context with strict system instructions: **never hallucinate specs or prices**.
   - Returns structured recommendations accompanied by direct frontend links.

2. **Content-Based Recommendation Engine:**
   - Computes similarity across products based on Category, Brand, Price Range, and Specifications.
   - Generates "Similar Items You May Like" and "Frequently Bought Together" directly from active MongoDB inventory.

---

## 7. Development Phases Matrix

- [x] **Phase 1:** Monorepo architecture & directory scaffolding.
- [ ] **Phase 2:** MongoDB & Redis shared foundation and connection modules.
- [ ] **Phase 3:** Auth & User Service (Flask + JWT + bcrypt + Redis Session).
- [ ] **Phase 4:** Product Service (FastAPI + Catalog CRUD + Search + Redis Caching).
- [ ] **Phase 5:** React Frontend Foundation + Product Catalog UI.
- [ ] **Phase 6:** Shopping Cart & Wishlist Implementation.
- [ ] **Phase 7:** Order Management, Checkout & Atomic Stock Deduction.
- [ ] **Phase 8:** Admin & Seller Dashboards with Real-time Analytics.
- [ ] **Phase 9:** AI Shopping Assistant & Recommendation Engine.
- [ ] **Phase 10:** API Gateway Configuration & Centralized Routing.
- [ ] **Phase 11:** Docker & Docker Compose Orchestration.
- [ ] **Phase 12:** End-to-End Testing, Pytest Suite & Verification.
