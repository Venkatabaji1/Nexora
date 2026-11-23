// MongoDB Docker Initialization Script for Nexora
db = db.getSiblingDB('nexora_db');

print("Initializing Nexora MongoDB Collections and Indexes...");

// Users Indexes
db.users.createIndex({ "email": 1 }, { unique: true, name: "idx_users_email_unique" });
db.users.createIndex({ "role": 1 }, { name: "idx_users_role" });
db.users.createIndex({ "is_approved": 1 }, { name: "idx_users_is_approved" });

// Products Indexes
db.products.createIndex(
    { "title": "text", "brand": "text", "description": "text" },
    { name: "idx_products_text_search", weights: { title: 10, brand: 5, description: 1 } }
);
db.products.createIndex({ "category_id": 1 }, { name: "idx_products_category" });
db.products.createIndex({ "price": 1 }, { name: "idx_products_price" });
db.products.createIndex({ "seller_id": 1 }, { name: "idx_products_seller" });
db.products.createIndex({ "is_active": 1 }, { name: "idx_products_is_active" });
db.products.createIndex({ "average_rating": -1 }, { name: "idx_products_rating" });

// Categories Indexes
db.categories.createIndex({ "slug": 1 }, { unique: true, name: "idx_categories_slug_unique" });

// Carts & Wishlists Indexes
db.carts.createIndex({ "user_id": 1 }, { unique: true, name: "idx_carts_user_unique" });
db.wishlists.createIndex({ "user_id": 1 }, { unique: true, name: "idx_wishlists_user_unique" });

// Orders Indexes
db.orders.createIndex({ "order_number": 1 }, { unique: true, name: "idx_orders_number_unique" });
db.orders.createIndex({ "user_id": 1 }, { name: "idx_orders_user" });
db.orders.createIndex({ "created_at": -1 }, { name: "idx_orders_created_at" });
db.orders.createIndex({ "order_status": 1 }, { name: "idx_orders_status" });
db.orders.createIndex({ "items.seller_id": 1 }, { name: "idx_orders_seller_items" });

// Reviews Indexes
db.reviews.createIndex({ "product_id": 1 }, { name: "idx_reviews_product" });
db.reviews.createIndex({ "product_id": 1, "user_id": 1 }, { unique: true, name: "idx_reviews_product_user_unique" });

// Seed Categories
const categories = [
    { name: "Smartphones", slug: "smartphones", icon: "Smartphone", description: "Latest 5G smartphones, flagship devices, and accessories.", created_at: new Date() },
    { name: "Laptops", slug: "laptops", icon: "Laptop", description: "High-performance coding, gaming, ultrabooks, and creator laptops.", created_at: new Date() },
    { name: "Headphones", slug: "headphones", icon: "Headphones", description: "Wireless ANC headphones, audiophile headsets, and true wireless earbuds.", created_at: new Date() },
    { name: "Smartwatches", slug: "smartwatches", icon: "Watch", description: "Health trackers, cellular smartwatches, and fitness bands.", created_at: new Date() },
    { name: "Keyboards and Mice", slug: "keyboards-and-mice", icon: "Keyboard", description: "Mechanical keyboards, ergonomic mice, and productivity input gear.", created_at: new Date() },
    { name: "Gaming Accessories", slug: "gaming-accessories", icon: "Gamepad2", description: "Controllers, streaming gear, gaming chairs, and RGB pads.", created_at: new Date() },
    { name: "Computer Components", slug: "computer-components", icon: "Cpu", description: "CPUs, GPUs, motherboards, RAM, NVMe SSDs, and power supplies.", created_at: new Date() },
    { name: "Smart Home Devices", slug: "smart-home-devices", icon: "Home", description: "Smart speakers, security cameras, automated lighting, and hubs.", created_at: new Date() }
];

categories.forEach(function(cat) {
    if (!db.categories.findOne({ slug: cat.slug })) {
        db.categories.insertOne(cat);
    }
});

print("Nexora MongoDB Docker Initialization Completed.");
