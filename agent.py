"""
Intelligent Shopping Agent Logic
Handles product search, filtering, comparison, recommendations, and cart management.
"""

import random
from datetime import datetime

# ─── Simulated Product Database ──────────────────────────────────────────────

PRODUCTS = [
    {"id": 1,  "name": "Apple iPhone 15 Pro",      "category": "Electronics", "price": 999.99,  "rating": 4.8, "brand": "Apple",    "stock": 15, "image": "📱", "description": "Latest iPhone with titanium design and A17 Pro chip."},
    {"id": 2,  "name": "Samsung Galaxy S24 Ultra",  "category": "Electronics", "price": 1199.99, "rating": 4.7, "brand": "Samsung",  "stock": 10, "image": "📱", "description": "Flagship Android phone with S Pen and 200MP camera."},
    {"id": 3,  "name": "Sony WH-1000XM5 Headphones","category": "Electronics", "price": 349.99,  "rating": 4.9, "brand": "Sony",     "stock": 25, "image": "🎧", "description": "Best-in-class noise cancelling wireless headphones."},
    {"id": 4,  "name": "Apple MacBook Air M3",       "category": "Computers",   "price": 1299.99, "rating": 4.9, "brand": "Apple",    "stock": 8,  "image": "💻", "description": "Ultra-thin laptop with M3 chip and all-day battery life."},
    {"id": 5,  "name": "Dell XPS 15",                "category": "Computers",   "price": 1499.99, "rating": 4.6, "brand": "Dell",     "stock": 6,  "image": "💻", "description": "Premium Windows laptop with OLED display."},
    {"id": 6,  "name": "Nike Air Max 270",            "category": "Footwear",    "price": 150.00,  "rating": 4.5, "brand": "Nike",     "stock": 50, "image": "👟", "description": "Iconic Air Max cushioning with modern style."},
    {"id": 7,  "name": "Adidas Ultraboost 23",        "category": "Footwear",    "price": 180.00,  "rating": 4.6, "brand": "Adidas",   "stock": 40, "image": "👟", "description": "Responsive running shoes with Boost midsole."},
    {"id": 8,  "name": "Levi's 511 Slim Jeans",       "category": "Clothing",    "price": 69.99,   "rating": 4.4, "brand": "Levi's",   "stock": 100,"image": "👖", "description": "Classic slim fit jeans with stretch comfort."},
    {"id": 9,  "name": "The North Face Jacket",        "category": "Clothing",    "price": 220.00,  "rating": 4.7, "brand": "TNF",      "stock": 30, "image": "🧥", "description": "Waterproof and windproof outdoor jacket."},
    {"id": 10, "name": "KitchenAid Stand Mixer",       "category": "Kitchen",     "price": 449.99,  "rating": 4.8, "brand": "KitchenAid","stock": 20,"image": "🍳", "description": "Professional 5-quart tilt-head stand mixer."},
    {"id": 11, "name": "Instant Pot Duo 7-in-1",       "category": "Kitchen",     "price": 99.99,   "rating": 4.7, "brand": "Instant",  "stock": 35, "image": "🫕", "description": "Multi-use pressure cooker, slow cooker, and more."},
    {"id": 12, "name": "Dyson V15 Vacuum",             "category": "Appliances",  "price": 749.99,  "rating": 4.8, "brand": "Dyson",    "stock": 12, "image": "🧹", "description": "Powerful cordless vacuum with laser dust detection."},
    {"id": 13, "name": "LG 55\" OLED TV",              "category": "Electronics", "price": 1299.99, "rating": 4.8, "brand": "LG",       "stock": 7,  "image": "📺", "description": "Perfect black levels with OLED display technology."},
    {"id": 14, "name": "iPad Pro 12.9\"",              "category": "Electronics", "price": 1099.99, "rating": 4.7, "brand": "Apple",    "stock": 18, "image": "📱", "description": "Professional tablet with M2 chip and Liquid Retina XDR."},
    {"id": 15, "name": "Fitbit Charge 6",              "category": "Wearables",   "price": 159.99,  "rating": 4.5, "brand": "Fitbit",   "stock": 45, "image": "⌚", "description": "Advanced fitness tracker with Google apps built-in."},
    {"id": 16, "name": "Canon EOS R50",                "category": "Cameras",     "price": 679.99,  "rating": 4.6, "brand": "Canon",    "stock": 10, "image": "📷", "description": "Compact mirrorless camera perfect for content creators."},
    {"id": 17, "name": "Bose SoundLink Speaker",       "category": "Electronics", "price": 129.99,  "rating": 4.6, "brand": "Bose",     "stock": 55, "image": "🔊", "description": "Portable Bluetooth speaker with 360° sound."},
    {"id": 18, "name": "Amazon Echo Dot (5th Gen)",    "category": "Smart Home",  "price": 49.99,   "rating": 4.4, "brand": "Amazon",   "stock": 80, "image": "🔵", "description": "Smart speaker with Alexa, improved sound."},
    {"id": 19, "name": "Philips Hue Starter Kit",      "category": "Smart Home",  "price": 199.99,  "rating": 4.5, "brand": "Philips",  "stock": 22, "image": "💡", "description": "Smart lighting system with millions of colors."},
    {"id": 20, "name": "LEGO Technic Bugatti",         "category": "Toys",        "price": 449.99,  "rating": 4.9, "brand": "LEGO",     "stock": 5,  "image": "🏎️", "description": "Iconic 1:8 scale Bugatti Chiron model."},
]

CATEGORIES = sorted(set(p["category"] for p in PRODUCTS))
BRANDS = sorted(set(p["brand"] for p in PRODUCTS))


# ─── Shopping Agent Class ─────────────────────────────────────────────────────

class ShoppingAgent:
    """An intelligent shopping agent that understands user intent and assists with shopping."""

    def __init__(self):
        self.products = PRODUCTS
        self.cart = []
        self.wishlist = []
        self.search_history = []
        self.conversation_history = []

    # ── Search & Filter ──────────────────────────────────────────────────────

    def search_products(self, query="", category=None, brand=None,
                        min_price=None, max_price=None, min_rating=None, sort_by="relevance"):
        """Search and filter products based on criteria."""
        results = self.products.copy()

        # Keyword search
        if query:
            q = query.lower()
            results = [
                p for p in results
                if q in p["name"].lower()
                or q in p["category"].lower()
                or q in p["brand"].lower()
                or q in p["description"].lower()
            ]
            self.search_history.append({"query": query, "timestamp": datetime.now().isoformat()})

        # Filters
        if category:
            results = [p for p in results if p["category"] == category]
        if brand:
            results = [p for p in results if p["brand"] == brand]
        if min_price is not None:
            results = [p for p in results if p["price"] >= min_price]
        if max_price is not None:
            results = [p for p in results if p["price"] <= max_price]
        if min_rating is not None:
            results = [p for p in results if p["rating"] >= min_rating]

        # Sorting
        sort_map = {
            "price_asc":  lambda p: p["price"],
            "price_desc": lambda p: -p["price"],
            "rating":     lambda p: -p["rating"],
            "name":       lambda p: p["name"],
            "relevance":  lambda p: -p["rating"],
        }
        results.sort(key=sort_map.get(sort_by, sort_map["relevance"]))
        return results

    def get_product(self, product_id):
        """Get a single product by ID."""
        return next((p for p in self.products if p["id"] == product_id), None)

    # ── Recommendations ──────────────────────────────────────────────────────

    def get_recommendations(self, product_id=None, limit=4):
        """Get smart product recommendations."""
        if product_id:
            product = self.get_product(product_id)
            if product:
                # Same category, different product
                recs = [
                    p for p in self.products
                    if p["category"] == product["category"] and p["id"] != product_id
                ]
                recs.sort(key=lambda x: -x["rating"])
                return recs[:limit]

        # Default: top-rated products
        top = sorted(self.products, key=lambda x: -x["rating"])
        return top[:limit]

    def get_deals(self):
        """Return best-value products (high rating, varied prices)."""
        deals = sorted(self.products, key=lambda x: -(x["rating"] * 10 / (x["price"] ** 0.3)))
        return deals[:6]

    # ── Cart Management ──────────────────────────────────────────────────────

    def add_to_cart(self, product_id, quantity=1):
        """Add a product to the cart."""
        product = self.get_product(product_id)
        if not product:
            return {"success": False, "message": "Product not found."}
        if quantity > product["stock"]:
            return {"success": False, "message": f"Only {product['stock']} in stock."}

        for item in self.cart:
            if item["product_id"] == product_id:
                item["quantity"] += quantity
                return {"success": True, "message": f"Updated quantity for {product['name']}."}

        self.cart.append({"product_id": product_id, "quantity": quantity, "product": product})
        return {"success": True, "message": f"{product['name']} added to cart!"}

    def remove_from_cart(self, product_id):
        """Remove a product from the cart."""
        self.cart = [i for i in self.cart if i["product_id"] != product_id]
        return {"success": True, "message": "Item removed from cart."}

    def update_cart_quantity(self, product_id, quantity):
        """Update quantity for a cart item."""
        for item in self.cart:
            if item["product_id"] == product_id:
                if quantity <= 0:
                    return self.remove_from_cart(product_id)
                item["quantity"] = quantity
                return {"success": True, "message": "Cart updated."}
        return {"success": False, "message": "Item not found in cart."}

    def get_cart_summary(self):
        """Return cart total and item count."""
        total = sum(i["product"]["price"] * i["quantity"] for i in self.cart)
        count = sum(i["quantity"] for i in self.cart)
        return {"items": self.cart, "total": round(total, 2), "count": count}

    def clear_cart(self):
        self.cart = []
        return {"success": True, "message": "Cart cleared."}

    # ── Wishlist ─────────────────────────────────────────────────────────────

    def toggle_wishlist(self, product_id):
        """Add or remove a product from the wishlist."""
        product = self.get_product(product_id)
        if not product:
            return {"success": False, "message": "Product not found."}
        ids = [i["id"] for i in self.wishlist]
        if product_id in ids:
            self.wishlist = [i for i in self.wishlist if i["id"] != product_id]
            return {"success": True, "in_wishlist": False, "message": "Removed from wishlist."}
        self.wishlist.append(product)
        return {"success": True, "in_wishlist": True, "message": "Added to wishlist!"}

    # ── AI Chat Agent ────────────────────────────────────────────────────────

    def chat(self, user_message):
        """Process a natural-language shopping query and return a smart response."""
        msg = user_message.lower().strip()
        self.conversation_history.append({"role": "user", "content": user_message})

        response = self._generate_response(msg, user_message)
        self.conversation_history.append({"role": "agent", "content": response["message"]})
        return response

    def _generate_response(self, msg, original):
        """Rule-based NLU for shopping intent detection."""
        # Greeting
        if any(w in msg for w in ["hello", "hi", "hey", "good morning", "good evening"]):
            return {
                "type": "greeting",
                "message": "👋 Hello! I'm your Intelligent Shopping Agent. I can help you find products, compare prices, manage your cart, and get personalized recommendations. What are you looking for today?",
                "products": self.get_recommendations(limit=4),
            }

        # Cart queries
        if any(w in msg for w in ["cart", "basket", "my items"]):
            summary = self.get_cart_summary()
            if summary["count"] == 0:
                return {"type": "cart", "message": "🛒 Your cart is empty. Browse our products and add something you like!", "products": []}
            return {"type": "cart", "message": f"🛒 You have {summary['count']} item(s) in your cart totalling **${summary['total']:.2f}**.", "cart": summary}

        # Budget-based recommendations
        if "under" in msg or "budget" in msg or "cheap" in msg or "affordable" in msg:
            budget = 100
            for word in msg.split():
                if word.replace("$", "").replace(",", "").isdigit():
                    budget = int(word.replace("$", "").replace(",", ""))
                    break
            results = self.search_products(max_price=budget, sort_by="rating")
            return {
                "type": "search",
                "message": f"💰 Here are the best products under **${budget}**, sorted by rating:",
                "products": results[:6],
            }

        # Best / top products
        if any(w in msg for w in ["best", "top", "popular", "recommend", "suggest"]):
            category = None
            for cat in CATEGORIES:
                if cat.lower() in msg:
                    category = cat
                    break
            results = self.search_products(category=category, sort_by="rating")
            label = f"in **{category}**" if category else "across all categories"
            return {
                "type": "recommendation",
                "message": f"⭐ Top-rated products {label}:",
                "products": results[:6],
            }

        # Deals
        if any(w in msg for w in ["deal", "sale", "discount", "offer", "value"]):
            return {
                "type": "deals",
                "message": "🏷️ Here are today's best value picks for you:",
                "products": self.get_deals(),
            }

        # Category search
        for cat in CATEGORIES:
            if cat.lower() in msg:
                results = self.search_products(category=cat, sort_by="rating")
                return {
                    "type": "search",
                    "message": f"🔍 Found **{len(results)}** products in **{cat}**:",
                    "products": results,
                }

        # General keyword search
        results = self.search_products(query=original)
        if results:
            return {
                "type": "search",
                "message": f"🔍 Found **{len(results)}** product(s) matching **\"{original}\"**:",
                "products": results,
            }

        return {
            "type": "not_found",
            "message": f"🤔 I couldn't find products matching **\"{original}\"**. Try searching by category (Electronics, Clothing, Kitchen...) or brand name.",
            "products": self.get_recommendations(limit=4),
        }


# ── Singleton instance ─────────────────────────────────────────────────────────
agent = ShoppingAgent()
