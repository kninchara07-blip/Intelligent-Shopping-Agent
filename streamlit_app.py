"""
Intelligent Shopping Agent — Streamlit UI
A rich interactive frontend that communicates with the Flask API.
Run with: streamlit run streamlit_app.py
"""

import streamlit as st
import requests
import json

# ── Config ──────────────────────────────────────────────────────
API_BASE = "https://intelligent-shopping-agent-k2x5.onrender.com/api"

st.set_page_config(
    page_title="🛍️ Intelligent Shopping Agent",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ──────────────────────────────────────────────────
st.markdown("""
<style>
/* Global */
[data-testid="stAppViewContainer"] { background: #f8fafc; }
[data-testid="stSidebar"] { background: #1e1b4b; }
[data-testid="stSidebar"] * { color: #e0e7ff !important; }
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stSlider label { color: #a5b4fc !important; font-size: 13px !important; }

/* Cards */
.product-card {
    background: white; border-radius: 14px; padding: 16px;
    border: 1px solid #e2e8f0; margin-bottom: 10px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.06);
    transition: transform 0.2s;
}
.product-card:hover { transform: translateY(-2px); }
.product-emoji { font-size: 52px; text-align: center; padding: 12px 0; }
.product-name  { font-weight: 700; font-size: 15px; color: #1e293b; margin-bottom: 4px; }
.product-brand { color: #64748b; font-size: 12px; margin-bottom: 6px; }
.product-price { font-size: 20px; font-weight: 900; color: #4f46e5; }
.product-rating{ color: #f59e0b; font-size: 13px; }
.badge-cat  { background: #ede9fe; color: #7c3aed; padding: 2px 10px; border-radius: 20px; font-size: 11px; font-weight: 600; }
.badge-stock{ background: #d1fae5; color: #059669; padding: 2px 10px; border-radius: 20px; font-size: 11px; font-weight: 600; }

/* Chat bubbles */
.msg-user  { background: #4f46e5; color: white; padding: 10px 16px; border-radius: 18px 18px 4px 18px; margin: 6px 0; display: inline-block; max-width: 80%; float: right; clear: both; }
.msg-agent { background: white; border: 1px solid #e2e8f0; padding: 10px 16px; border-radius: 18px 18px 18px 4px; margin: 6px 0; display: inline-block; max-width: 80%; float: left; clear: both; }
.chat-wrap { overflow: hidden; }

/* Stat cards */
.stat-box { background: white; border-radius: 12px; padding: 18px; text-align: center; border: 1px solid #e2e8f0; box-shadow: 0 2px 8px rgba(0,0,0,0.05); }
.stat-num  { font-size: 32px; font-weight: 900; color: #4f46e5; display: block; }
.stat-lbl  { font-size: 11px; color: #64748b; text-transform: uppercase; letter-spacing: 0.8px; }

/* Hero */
.hero-box {
    background: linear-gradient(135deg, #4f46e5, #7c3aed);
    border-radius: 18px; padding: 36px; color: white;
    text-align: center; margin-bottom: 24px;
}
.hero-box h1 { font-size: 2rem; font-weight: 800; margin-bottom: 8px; }
.hero-box p  { opacity: 0.85; font-size: 15px; }

/* Buttons */
div.stButton > button {
    border-radius: 8px !important;
    font-weight: 600 !important;
    transition: all 0.2s !important;
}
</style>
""", unsafe_allow_html=True)


# ── API Helpers ──────────────────────────────────────────────────
def get_api_session():
    if "api_session" not in st.session_state:
        st.session_state.api_session = requests.Session()
    return st.session_state.api_session


def api_get(endpoint, params=None):
    try:
        r = get_api_session().get(
            f"{API_BASE}{endpoint}",
            params=params,
            timeout=20
        )
        return r.json()
    except Exception as e:
        return {"error": str(e)}


def api_post(endpoint, payload):
    try:
        r = get_api_session().post(
            f"{API_BASE}{endpoint}",
            json=payload,
            timeout=20
        )
        return r.json()
    except Exception as e:
        return {"error": str(e)}


def check_server():
    try:
        r = get_api_session().get(
            f"{API_BASE}/stats",
            timeout=20
        )
        return r.status_code == 200
    except Exception:
        return False


# ── Session State ────────────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {"role": "agent", "content": "👋 Hi! I'm your Intelligent Shopping Agent. Ask me to find products, compare prices, or get recommendations!"}
    ]
if "cart_count"   not in st.session_state: st.session_state.cart_count = 0
if "wish_count"   not in st.session_state: st.session_state.wish_count = 0
if "page"         not in st.session_state: st.session_state.page = "🏠 Home"


# ── Helper: Product Card ─────────────────────────────────────────
def render_product_card(p, col, show_actions=True):
    with col:
        with st.container():
            st.markdown(f"""
            <div class="product-card">
              <div class="product-emoji">{p['image']}</div>
              <div class="product-name">{p['name']}</div>
              <div class="product-brand">{p['brand']}</div>
              <span class="badge-cat">{p['category']}</span>&nbsp;
              <span class="badge-stock">📦 {p['stock']} left</span>
              <div class="product-rating">{'★' * int(p['rating'])} {p['rating']}</div>
              <div class="product-price">${p['price']:.2f}</div>
            </div>
            """, unsafe_allow_html=True)
            if show_actions:
                c1, c2 = st.columns([2, 1])
                with c1:
                    if st.button("🛒 Add to Cart", key=f"cart_{p['id']}_{col}"):
                        res = api_post("/cart/add", {"product_id": p["id"], "quantity": 1})
                        if res.get("success"):
                            st.success(res["message"])
                            st.session_state.cart_count += 1
                        else:
                            st.error(res.get("message", "Error"))
                with c2:
                    if st.button("🤍", key=f"wish_{p['id']}_{col}"):
                        res = api_post("/wishlist/toggle", {"product_id": p["id"]})
                        if res.get("success"):
                            st.info(res["message"])


# ── Sidebar ──────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🛍️ Shopping Agent")
    st.markdown("---")

    server_ok = check_server()
    if server_ok:
        st.markdown("🟢 **Flask Server: Connected**")
    else:
        st.markdown("🔴 **Flask Server: Offline**")
        st.warning("Start Flask: `python app.py`")

    st.markdown("---")

    page = st.radio(
        "Navigate",
        ["🏠 Home", "🔍 Browse Products", "🤖 AI Chat Agent",
         "🏷️ Deals", "❤️ Wishlist", "🛒 Cart", "📊 Dashboard"],
        key="nav_page",
    )
    st.session_state.page = page

    st.markdown("---")

    # Quick stats in sidebar
    if server_ok:
        stats = api_get("/stats")
        if "total_products" in stats:
            st.markdown(f"**🛍️ {stats['total_products']}** Products")
            st.markdown(f"**📂 {stats['categories']}** Categories")
            st.markdown(f"**🛒 {stats['cart_items']}** In Cart")
            st.markdown(f"**❤️ {stats['wishlist_count']}** Wishlist")

    st.markdown("---")
    st.markdown("**🌐 Flask Web UI**")
    st.markdown("[Open Flask UI →](http://localhost:5000)", unsafe_allow_html=True)


# ── Server Offline Warning ───────────────────────────────────────
if not check_server():
    st.error("⚠️ **Flask server is not running.** Please start it with `python app.py` in a separate terminal.")
    st.code("python app.py", language="bash")
    st.stop()


# ═══════════════════════════════════════════════════════════════
# PAGES
# ═══════════════════════════════════════════════════════════════

# ── HOME ────────────────────────────────────────────────────────
if page == "🏠 Home":
    st.markdown("""
    <div class="hero-box">
      <h1>🤖 Intelligent Shopping Agent</h1>
      <p>Powered by AI · Smart Recommendations · Seamless Shopping Experience</p>
    </div>
    """, unsafe_allow_html=True)

    # Stats row
    stats = api_get("/stats")
    c1, c2, c3, c4 = st.columns(4)
    for col, num, label in [
        (c1, stats.get("total_products", "—"), "Products"),
        (c2, stats.get("categories", "—"),     "Categories"),
        (c3, stats.get("cart_items", 0),        "In Cart"),
        (c4, stats.get("wishlist_count", 0),    "Wishlist"),
    ]:
        col.markdown(f"""<div class="stat-box"><span class="stat-num">{num}</span><span class="stat-lbl">{label}</span></div>""", unsafe_allow_html=True)

    st.markdown("---")

    # Hero search
    st.subheader("🔍 Quick Search")
    col_s, col_b = st.columns([4, 1])
    with col_s:
        q = st.text_input("", placeholder="Search products, brands, categories...", label_visibility="collapsed")
    with col_b:
        do_search = st.button("Search 🔍", use_container_width=True)

    if do_search and q:
        results = api_get("/products", {"q": q, "sort_by": "rating"})
        st.markdown(f"**Found {results.get('count', 0)} results for '{q}'**")
        prods = results.get("products", [])
        if prods:
            cols = st.columns(min(4, len(prods)))
            for i, p in enumerate(prods[:8]):
                render_product_card(p, cols[i % 4])
        else:
            st.info("No products found. Try a different search term.")
    else:
        # Featured
        st.subheader("⭐ Featured Products")
        recs = api_get("/recommendations", {"limit": 8})
        prods = recs.get("products", [])
        if prods:
            cols = st.columns(4)
            for i, p in enumerate(prods[:8]):
                render_product_card(p, cols[i % 4])

    st.markdown("---")

    # Category quick-browse
    st.subheader("📂 Shop by Category")
    cats = api_get("/categories").get("categories", [])
    emoji_map = {
        "Electronics": "📱", "Computers": "💻", "Footwear": "👟",
        "Clothing": "👗", "Kitchen": "🍳", "Appliances": "🧹",
        "Smart Home": "🏠", "Wearables": "⌚", "Cameras": "📷",
        "Toys": "🎮",
    }
    if cats:
        cat_cols = st.columns(min(5, len(cats)))
        for i, cat in enumerate(cats):
            with cat_cols[i % 5]:
                if st.button(f"{emoji_map.get(cat, '🛍️')} {cat}", use_container_width=True):
                    st.session_state.page = "🔍 Browse Products"
                    st.session_state["selected_category"] = cat
                    st.rerun()


# ── BROWSE PRODUCTS ─────────────────────────────────────────────
elif page == "🔍 Browse Products":
    st.title("🔍 Browse Products")

    # Filters
    with st.expander("🎛️ Filters & Sort", expanded=True):
        fc1, fc2, fc3 = st.columns(3)
        with fc1:
            search_q = st.text_input("🔍 Search", placeholder="Keywords...")
            categories = [""] + api_get("/categories").get("categories", [])
            cat_default = 0
            if "selected_category" in st.session_state and st.session_state["selected_category"] in categories:
                cat_default = categories.index(st.session_state["selected_category"])
            selected_cat = st.selectbox("📂 Category", categories, index=cat_default)
        with fc2:
            brands = [""] + api_get("/brands").get("brands", [])
            selected_brand = st.selectbox("🏷️ Brand", brands)
            sort_options = {
                "Relevance": "relevance", "Price: Low → High": "price_asc",
                "Price: High → Low": "price_desc", "Top Rated": "rating",
                "Name A–Z": "name",
            }
            sort_label = st.selectbox("🔽 Sort By", list(sort_options.keys()))
        with fc3:
            min_p = st.number_input("Min Price ($)", min_value=0.0, value=0.0, step=10.0)
            max_p = st.number_input("Max Price ($)", min_value=0.0, value=2000.0, step=10.0)
            min_r = st.slider("Min Rating ⭐", 1.0, 5.0, 1.0, 0.1)

    params = {
        "q":          search_q,
        "category":   selected_cat   or None,
        "brand":      selected_brand or None,
        "sort_by":    sort_options[sort_label],
        "min_price":  min_p if min_p > 0 else None,
        "max_price":  max_p if max_p < 2000 else None,
        "min_rating": min_r if min_r > 1.0 else None,
    }
    params = {k: v for k, v in params.items() if v is not None}

    result = api_get("/products", params)
    prods  = result.get("products", [])

    st.markdown(f"**{result.get('count', 0)} product(s) found**")

    if prods:
        cols = st.columns(4)
        for i, p in enumerate(prods):
            render_product_card(p, cols[i % 4])
    else:
        st.info("No products match your filters. Try adjusting them.")


# ── AI CHAT AGENT ────────────────────────────────────────────────
elif page == "🤖 AI Chat Agent":
    st.title("🤖 AI Shopping Chat Agent")
    st.caption("Ask me anything about products, prices, recommendations, or your cart!")

    # Chat display
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                with st.chat_message("user", avatar="👤"):
                    st.markdown(msg["content"])
            else:
                with st.chat_message("assistant", avatar="🤖"):
                    st.markdown(msg["content"])

    # Quick suggestions
    st.markdown("**💡 Quick suggestions:**")
    sugg_cols = st.columns(5)
    suggestions = ["Best electronics", "Under $200", "Top rated", "Deals today", "My cart"]
    for i, sugg in enumerate(suggestions):
        with sugg_cols[i]:
            if st.button(sugg, use_container_width=True):
                st.session_state._quick_msg = sugg
                st.rerun()

    # Send a quick-suggestion message if one was set
    if "_quick_msg" in st.session_state:
        user_input = st.session_state.pop("_quick_msg")
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        response = api_post("/chat", {"message": user_input})
        bot_msg = response.get("message", "Sorry, I could not process that.")
        st.session_state.chat_history.append({"role": "agent", "content": bot_msg})
        prods = response.get("products", [])
        if prods:
            names = ", ".join(p["name"] for p in prods[:3])
            st.session_state.chat_history.append({
                "role": "agent",
                "content": f"🛍️ Showing: {names}{'...' if len(prods) > 3 else ''}",
            })
        st.rerun()

    # Chat input
    if user_input := st.chat_input("Type your message..."):
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        response = api_post("/chat", {"message": user_input})
        bot_msg = response.get("message", "Sorry, I could not process that.")
        st.session_state.chat_history.append({"role": "agent", "content": bot_msg})

        prods = response.get("products", [])
        if prods:
            st.session_state.chat_history.append({
                "role": "agent",
                "content": "Here are some products you might like 👇",
            })
        st.rerun()

    # Show last chat products below
    if st.session_state.chat_history:
        last_response = api_post("/chat", {"message": st.session_state.chat_history[-1]["content"]}) \
            if st.session_state.chat_history[-1]["role"] == "user" else {}
        prods = last_response.get("products", []) if last_response else []

    # Always show latest recommended products
    recs = api_get("/recommendations", {"limit": 4})
    if recs.get("products"):
        st.markdown("---")
        st.markdown("**📌 You might also like:**")
        rec_cols = st.columns(4)
        for i, p in enumerate(recs["products"]):
            render_product_card(p, rec_cols[i % 4])


# ── DEALS ────────────────────────────────────────────────────────
elif page == "🏷️ Deals":
    st.title("🏷️ Best Value Deals")
    st.caption("Hand-picked by your intelligent shopping agent")

    deals = api_get("/deals").get("products", [])
    if deals:
        cols = st.columns(3)
        for i, p in enumerate(deals):
            with cols[i % 3]:
                st.markdown(f"""
                <div class="product-card">
                  <div style="position:absolute;top:10px;right:10px;background:#ef4444;color:white;
                              padding:3px 10px;border-radius:20px;font-size:11px;font-weight:700;">HOT DEAL</div>
                  <div class="product-emoji">{p['image']}</div>
                  <div class="product-name">{p['name']}</div>
                  <div class="product-brand">{p['brand']}</div>
                  <div class="product-rating">{'★' * int(p['rating'])} {p['rating']}/5</div>
                  <div class="product-price">${p['price']:.2f}</div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"🛒 Add to Cart", key=f"deal_cart_{p['id']}"):
                    res = api_post("/cart/add", {"product_id": p["id"], "quantity": 1})
                    st.success(res.get("message", "Added!")) if res.get("success") else st.error(res.get("message"))
    else:
        st.info("No deals available right now.")


# ── WISHLIST ─────────────────────────────────────────────────────
elif page == "❤️ Wishlist":
    st.title("❤️ My Wishlist")

    data = api_get("/wishlist")
    if data.get("count", 0) == 0:
        st.info("💝 Your wishlist is empty. Heart some products to save them here!")
    else:
        st.markdown(f"**{data['count']} saved item(s)**")
        cols = st.columns(4)
        for i, p in enumerate(data["wishlist"]):
            with cols[i % 4]:
                st.markdown(f"""
                <div class="product-card">
                  <div class="product-emoji">{p['image']}</div>
                  <div class="product-name">{p['name']}</div>
                  <div class="product-brand">{p['brand']}</div>
                  <div class="product-price">${p['price']:.2f}</div>
                </div>
                """, unsafe_allow_html=True)
                c1, c2 = st.columns(2)
                with c1:
                    if st.button("🛒 Cart", key=f"wc_{p['id']}"):
                        res = api_post("/cart/add", {"product_id": p["id"], "quantity": 1})
                        st.success("Added!") if res.get("success") else st.error(res.get("message"))
                with c2:
                    if st.button("💔 Remove", key=f"wr_{p['id']}"):
                        api_post("/wishlist/toggle", {"product_id": p["id"]})
                        st.rerun()


# ── CART ─────────────────────────────────────────────────────────
elif page == "🛒 Cart":
    st.title("🛒 Shopping Cart")

    cart = api_get("/cart")
    items = cart.get("items", [])

    if not items:
        st.info("🛒 Your cart is empty. Browse products and add something you like!")
    else:
        col_items, col_summary = st.columns([2, 1])

        with col_items:
            for item in items:
                p = item["product"]
                with st.container():
                    st.markdown(f"""
                    <div class="product-card" style="display:flex;gap:16px;align-items:center;">
                      <div style="font-size:48px">{p['image']}</div>
                      <div style="flex:1">
                        <div class="product-name">{p['name']}</div>
                        <div class="product-brand">{p['brand']}</div>
                        <div class="product-price">${p['price']:.2f} × {item['quantity']} = <strong>${p['price'] * item['quantity']:.2f}</strong></div>
                      </div>
                    </div>
                    """, unsafe_allow_html=True)

                    btn1, btn2, btn3 = st.columns([1, 1, 1])
                    with btn1:
                        if st.button("−", key=f"minus_{item['product_id']}"):
                            api_post("/cart/update", {"product_id": item["product_id"], "quantity": item["quantity"] - 1})
                            st.rerun()
                    with btn2:
                        if st.button("+", key=f"plus_{item['product_id']}"):
                            api_post("/cart/update", {"product_id": item["product_id"], "quantity": item["quantity"] + 1})
                            st.rerun()
                    with btn3:
                        if st.button("🗑️ Remove", key=f"remove_{item['product_id']}"):
                            api_post("/cart/remove", {"product_id": item["product_id"]})
                            st.rerun()

        with col_summary:
            st.markdown("### 📋 Order Summary")
            st.markdown(f"**Items:** {cart.get('count', 0)}")
            st.markdown(f"**Shipping:** 🆓 Free")
            st.markdown(f"### Total: **${cart.get('total', 0):.2f}**")
            st.markdown("---")

            if st.button("✅ Checkout", use_container_width=True, type="primary"):
                api_post("/cart/clear", {})
                st.success(f"🎉 Order placed! Total: ${cart.get('total', 0):.2f}")
                st.balloons()
                st.rerun()

            if st.button("🗑️ Clear Cart", use_container_width=True):
                api_post("/cart/clear", {})
                st.rerun()


# ── DASHBOARD ────────────────────────────────────────────────────
elif page == "📊 Dashboard":
    st.title("📊 Shopping Dashboard")

    stats = api_get("/stats")
    deals = api_get("/deals").get("products", [])

    # Key metrics
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Products",  stats.get("total_products", 0))
    m2.metric("Categories",      stats.get("categories", 0))
    m3.metric("Cart Items",      stats.get("cart_items", 0))
    m4.metric("Cart Total",      f"${stats.get('cart_total', 0):.2f}")

    st.markdown("---")

    # Category distribution chart data
    cats_data = api_get("/categories").get("categories", [])
    if cats_data:
        st.subheader("📂 Product Distribution by Category")
        cat_counts = {}
        all_prods = api_get("/products").get("products", [])
        for p in all_prods:
            cat_counts[p["category"]] = cat_counts.get(p["category"], 0) + 1

        import pandas as pd
        df_cat = pd.DataFrame({
            "Category": list(cat_counts.keys()),
            "Products": list(cat_counts.values()),
        }).sort_values("Products", ascending=False)
        st.bar_chart(df_cat.set_index("Category"))

    # Price distribution
    st.subheader("💰 Price Range Overview")
    if all_prods:
        df_price = pd.DataFrame([
            {"Product": p["name"][:20], "Price": p["price"], "Rating": p["rating"]}
            for p in all_prods
        ])
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("**Price Distribution**")
            st.bar_chart(df_price.set_index("Product")["Price"])
        with col_b:
            st.markdown("**Top Rated Products**")
            top5 = df_price.nlargest(5, "Rating")[["Product", "Rating"]]
            st.dataframe(top5, use_container_width=True, hide_index=True)

    # Recent searches
    history = api_get("/chat/history").get("history", [])
    if history:
        st.subheader("💬 Recent Conversations")
        for msg in history[-6:]:
            icon = "👤" if msg["role"] == "user" else "🤖"
            st.markdown(f"{icon} **{msg['role'].title()}:** {msg['content']}")
