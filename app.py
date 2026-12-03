"""
Intelligent Shopping Agent — Flask Backend
Provides REST API endpoints for the Streamlit frontend.
"""

from flask import Flask, request, jsonify, render_template, session
from flask_cors import CORS
import uuid
from agent import ShoppingAgent, PRODUCTS, CATEGORIES, BRANDS

app = Flask(__name__)
app.secret_key = "shopping-agent-secret-2024"
CORS(app)

# ── Per-session agents ─────────────────────────────────────────────────────────
# In production use Redis; for demo, store agents in memory keyed by session id.
_agents: dict[str, ShoppingAgent] = {}

def get_agent() -> ShoppingAgent:
    sid = session.get("sid")
    if not sid:
        sid = str(uuid.uuid4())
        session["sid"] = sid
    if sid not in _agents:
        _agents[sid] = ShoppingAgent()
    return _agents[sid]


# ═══════════════════════════════════════════════════════════════════════════════
# HTML Interface (Flask-rendered UI)
# ═══════════════════════════════════════════════════════════════════════════════

@app.route("/")
def index():
    """Serve the main Flask web interface."""
    return render_template("index.html")


# ═══════════════════════════════════════════════════════════════════════════════
# REST API
# ═══════════════════════════════════════════════════════════════════════════════

# ── Products ──────────────────────────────────────────────────────────────────

@app.route("/api/products", methods=["GET"])
def api_products():
    """Search and filter products."""
    ag = get_agent()
    query     = request.args.get("q", "")
    category  = request.args.get("category")
    brand     = request.args.get("brand")
    min_price = request.args.get("min_price", type=float)
    max_price = request.args.get("max_price", type=float)
    min_rating= request.args.get("min_rating", type=float)
    sort_by   = request.args.get("sort_by", "relevance")

    results = ag.search_products(
        query=query,
        category=category if category else None,
        brand=brand if brand else None,
        min_price=min_price,
        max_price=max_price,
        min_rating=min_rating,
        sort_by=sort_by,
    )
    return jsonify({"products": results, "count": len(results)})


@app.route("/api/products/<int:product_id>", methods=["GET"])
def api_product_detail(product_id):
    """Get a single product and its recommendations."""
    ag = get_agent()
    product = ag.get_product(product_id)
    if not product:
        return jsonify({"error": "Product not found"}), 404
    recommendations = ag.get_recommendations(product_id=product_id)
    return jsonify({"product": product, "recommendations": recommendations})


@app.route("/api/categories", methods=["GET"])
def api_categories():
    return jsonify({"categories": CATEGORIES})


@app.route("/api/brands", methods=["GET"])
def api_brands():
    return jsonify({"brands": BRANDS})


@app.route("/api/deals", methods=["GET"])
def api_deals():
    ag = get_agent()
    return jsonify({"products": ag.get_deals()})


@app.route("/api/recommendations", methods=["GET"])
def api_recommendations():
    ag = get_agent()
    product_id = request.args.get("product_id", type=int)
    limit = request.args.get("limit", 4, type=int)
    return jsonify({"products": ag.get_recommendations(product_id=product_id, limit=limit)})


# ── Cart ──────────────────────────────────────────────────────────────────────

@app.route("/api/cart", methods=["GET"])
def api_get_cart():
    ag = get_agent()
    return jsonify(ag.get_cart_summary())


@app.route("/api/cart/add", methods=["POST"])
def api_add_to_cart():
    ag = get_agent()
    data = request.get_json()
    product_id = data.get("product_id")
    quantity   = data.get("quantity", 1)
    result = ag.add_to_cart(product_id, quantity)
    return jsonify(result)


@app.route("/api/cart/remove", methods=["POST"])
def api_remove_from_cart():
    ag = get_agent()
    data = request.get_json()
    result = ag.remove_from_cart(data.get("product_id"))
    return jsonify(result)


@app.route("/api/cart/update", methods=["POST"])
def api_update_cart():
    ag = get_agent()
    data = request.get_json()
    result = ag.update_cart_quantity(data.get("product_id"), data.get("quantity"))
    return jsonify(result)


@app.route("/api/cart/clear", methods=["POST"])
def api_clear_cart():
    ag = get_agent()
    return jsonify(ag.clear_cart())


# ── Wishlist ──────────────────────────────────────────────────────────────────

@app.route("/api/wishlist", methods=["GET"])
def api_get_wishlist():
    ag = get_agent()
    return jsonify({"wishlist": ag.wishlist, "count": len(ag.wishlist)})


@app.route("/api/wishlist/toggle", methods=["POST"])
def api_toggle_wishlist():
    ag = get_agent()
    data = request.get_json()
    result = ag.toggle_wishlist(data.get("product_id"))
    return jsonify(result)


# ── Chat Agent ────────────────────────────────────────────────────────────────

@app.route("/api/chat", methods=["POST"])
def api_chat():
    ag = get_agent()
    data = request.get_json()
    message = data.get("message", "").strip()
    if not message:
        return jsonify({"error": "Message is required"}), 400
    response = ag.chat(message)
    return jsonify(response)


@app.route("/api/chat/history", methods=["GET"])
def api_chat_history():
    ag = get_agent()
    return jsonify({"history": ag.conversation_history})


# ── Stats ─────────────────────────────────────────────────────────────────────

@app.route("/api/stats", methods=["GET"])
def api_stats():
    ag = get_agent()
    cart = ag.get_cart_summary()
    return jsonify({
        "total_products": len(PRODUCTS),
        "categories": len(CATEGORIES),
        "brands": len(BRANDS),
        "cart_items": cart["count"],
        "cart_total": cart["total"],
        "wishlist_count": len(ag.wishlist),
        "searches": len(ag.search_history),
    })


# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("🛍️  Intelligent Shopping Agent — Flask Server")
    print("=" * 50)
    print("🌐 Web UI:   http://localhost:5000")
    print("📡 API Base: http://localhost:5000/api")
    print("=" * 50)
    app.run(debug=True, port=5000)
