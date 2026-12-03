/* ── Utility helpers ─────────────────────────────────────────────
   Full shopping agent JS: products, cart, wishlist, chat, modal.
───────────────────────────────────────────────────────────────── */

const API = "";  // same origin

// ── State ──────────────────────────────────────────────────────
let wishlistIds = new Set();
let cartCount   = 0;
let wishCount   = 0;

// ── Boot ───────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  loadStats();
  loadFeatured();
  loadCategories();
  loadBrands();
  loadProducts();
  loadDeals();
  loadWishlist();
  updateCartBadge();
});

// ── Section Navigation ─────────────────────────────────────────
function showSection(name) {
  document.querySelectorAll(".section").forEach(s => s.classList.remove("active"));
  const el = document.getElementById("section-" + name);
  if (el) el.classList.add("active");

  if (name === "cart")     loadCart();
  if (name === "wishlist") loadWishlist();
  if (name === "deals")    loadDeals();
  if (name === "products") loadProducts();
}

// ── Stats ──────────────────────────────────────────────────────
async function loadStats() {
  try {
    const r = await fetch(`${API}/api/stats`);
    const d = await r.json();
    document.getElementById("stat-products").textContent   = d.total_products;
    document.getElementById("stat-categories").textContent = d.categories;
    document.getElementById("stat-brands").textContent     = d.brands;
    document.getElementById("stat-cart").textContent       = d.cart_items;
    updateBadge("cart-badge", d.cart_items);
    updateBadge("wishlist-badge", d.wishlist_count);
    cartCount  = d.cart_items;
    wishCount  = d.wishlist_count;
  } catch(e) { console.warn("stats error", e); }
}

// ── Products ───────────────────────────────────────────────────
async function loadFeatured() {
  const r = await fetch(`${API}/api/recommendations?limit=8`);
  const d = await r.json();
  renderProducts(d.products, "featured-grid");
}

async function loadProducts(overrideQuery) {
  const q         = overrideQuery ?? document.getElementById("search-input")?.value ?? "";
  const category  = document.getElementById("filter-category")?.value ?? "";
  const brand     = document.getElementById("filter-brand")?.value ?? "";
  const sort_by   = document.getElementById("filter-sort")?.value ?? "relevance";
  const min_price = document.getElementById("min-price")?.value;
  const max_price = document.getElementById("max-price")?.value;

  let url = `${API}/api/products?q=${encodeURIComponent(q)}&sort_by=${sort_by}`;
  if (category)  url += `&category=${encodeURIComponent(category)}`;
  if (brand)     url += `&brand=${encodeURIComponent(brand)}`;
  if (min_price) url += `&min_price=${min_price}`;
  if (max_price) url += `&max_price=${max_price}`;

  const r = await fetch(url);
  const d = await r.json();
  document.getElementById("product-count").textContent = `${d.count} product(s) found`;
  renderProducts(d.products, "product-grid");
}

function filterProducts() { loadProducts(); }

async function loadDeals() {
  const r = await fetch(`${API}/api/deals`);
  const d = await r.json();
  renderProducts(d.products, "deals-grid");
}

async function loadCategories() {
  const r = await fetch(`${API}/api/categories`);
  const d = await r.json();
  const sel = document.getElementById("filter-category");
  if (!sel) return;
  d.categories.forEach(c => {
    const o = document.createElement("option");
    o.value = c; o.textContent = c;
    sel.appendChild(o);
  });
}

async function loadBrands() {
  const r = await fetch(`${API}/api/brands`);
  const d = await r.json();
  const sel = document.getElementById("filter-brand");
  if (!sel) return;
  d.brands.forEach(b => {
    const o = document.createElement("option");
    o.value = b; o.textContent = b;
    sel.appendChild(o);
  });
}

// ── Render Products ────────────────────────────────────────────
function renderProducts(products, containerId) {
  const grid = document.getElementById(containerId);
  if (!grid) return;

  if (!products || products.length === 0) {
    grid.innerHTML = `<div class="empty-state">😕 No products found.</div>`;
    return;
  }

  grid.innerHTML = products.map(p => `
    <div class="product-card" onclick="openProduct(${p.id})">
      <div class="card-image">${p.image}</div>
      <div class="card-body">
        <div class="card-category">${p.category}</div>
        <div class="card-name">${p.name}</div>
        <div class="card-brand">${p.brand}</div>
        <div class="card-rating">
          <span class="stars">${starsHtml(p.rating)}</span>
          <span>${p.rating}</span>
        </div>
        <div class="card-footer">
          <span class="card-price">$${p.price.toFixed(2)}</span>
          <span class="card-stock">${p.stock > 0 ? `✅ ${p.stock} left` : '❌ Out of stock'}</span>
        </div>
      </div>
      <div class="card-actions" onclick="event.stopPropagation()">
        <button class="btn-cart" onclick="addToCart(${p.id})">🛒 Add to Cart</button>
        <button class="btn-wish ${wishlistIds.has(p.id) ? 'active' : ''}" 
                id="wish-${p.id}" onclick="toggleWish(${p.id})">
          ${wishlistIds.has(p.id) ? '❤️' : '🤍'}
        </button>
      </div>
    </div>
  `).join("");
}

function starsHtml(r) {
  const full  = Math.floor(r);
  const half  = r - full >= 0.5 ? 1 : 0;
  const empty = 5 - full - half;
  return "★".repeat(full) + (half ? "½" : "") + "☆".repeat(empty);
}

// ── Product Detail Modal ────────────────────────────────────────
async function openProduct(id) {
  const r = await fetch(`${API}/api/products/${id}`);
  const d = await r.json();
  const p = d.product;

  document.getElementById("modal-body").innerHTML = `
    <div class="modal-emoji">${p.image}</div>
    <div class="modal-name">${p.name}</div>
    <div class="modal-desc">${p.description}</div>
    <div class="modal-meta">
      <span class="meta-tag">📂 ${p.category}</span>
      <span class="meta-tag">🏷️ ${p.brand}</span>
      <span class="meta-tag">⭐ ${p.rating}/5</span>
      <span class="meta-tag green">📦 ${p.stock} in stock</span>
    </div>
    <div class="modal-price">$${p.price.toFixed(2)}</div>
    <div class="modal-actions">
      <button class="btn-cart" onclick="addToCart(${p.id}); closeModal()">🛒 Add to Cart</button>
      <button class="btn-wish ${wishlistIds.has(p.id) ? 'active' : ''}" 
              id="modal-wish-${p.id}" onclick="toggleWish(${p.id})">
        ${wishlistIds.has(p.id) ? '❤️ Saved' : '🤍 Save'}
      </button>
    </div>
    ${d.recommendations.length > 0 ? `
      <div class="recs-title">📌 Similar Products</div>
      <div style="display:flex;gap:10px;flex-wrap:wrap;">
        ${d.recommendations.slice(0, 3).map(r => `
          <div style="background:var(--bg);border:1px solid var(--border);border-radius:10px;padding:12px;cursor:pointer;width:140px;text-align:center;"
               onclick="closeModal(); setTimeout(()=>openProduct(${r.id}),200)">
            <div style="font-size:36px">${r.image}</div>
            <div style="font-size:12px;font-weight:600;margin-top:4px">${r.name}</div>
            <div style="color:var(--primary);font-weight:700;font-size:13px">$${r.price.toFixed(2)}</div>
          </div>
        `).join("")}
      </div>
    ` : ""}
  `;

  document.getElementById("product-modal").classList.add("open");
}

function closeModal() {
  document.getElementById("product-modal").classList.remove("open");
}

// ── Cart ────────────────────────────────────────────────────────
async function addToCart(productId, qty = 1) {
  const r = await fetch(`${API}/api/cart/add`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ product_id: productId, quantity: qty }),
  });
  const d = await r.json();
  if (d.success) {
    showToast(d.message, "success");
    loadStats();
  } else {
    showToast(d.message, "error");
  }
}

async function loadCart() {
  const r = await fetch(`${API}/api/cart`);
  const d = await r.json();
  updateBadge("cart-badge", d.count);
  document.getElementById("stat-cart").textContent = d.count;

  const itemsEl   = document.getElementById("cart-items");
  const summaryEl = document.getElementById("cart-summary-box");

  if (d.count === 0) {
    itemsEl.innerHTML = `<div class="empty-state">🛒 Your cart is empty. Browse products and add something you like!</div>`;
    summaryEl.style.display = "none";
    return;
  }

  summaryEl.style.display = "block";
  document.getElementById("cart-subtotal").textContent = `$${d.total.toFixed(2)}`;
  document.getElementById("cart-total").textContent    = `$${d.total.toFixed(2)}`;

  itemsEl.innerHTML = d.items.map(item => `
    <div class="cart-item" id="cart-item-${item.product_id}">
      <div class="cart-item-emoji">${item.product.image}</div>
      <div class="cart-item-info">
        <div class="cart-item-name">${item.product.name}</div>
        <div class="cart-item-brand">${item.product.brand} · ${item.product.category}</div>
        <div class="cart-item-price">$${item.product.price.toFixed(2)} each</div>
      </div>
      <div class="cart-qty">
        <button class="qty-btn" onclick="updateQty(${item.product_id}, ${item.quantity - 1})">−</button>
        <span class="qty-num">${item.quantity}</span>
        <button class="qty-btn" onclick="updateQty(${item.product_id}, ${item.quantity + 1})">+</button>
      </div>
      <button class="remove-btn" onclick="removeFromCart(${item.product_id})">🗑️</button>
    </div>
  `).join("");
}

async function removeFromCart(productId) {
  await fetch(`${API}/api/cart/remove`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ product_id: productId }),
  });
  showToast("Item removed from cart.", "success");
  loadCart(); loadStats();
}

async function updateQty(productId, qty) {
  await fetch(`${API}/api/cart/update`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ product_id: productId, quantity: qty }),
  });
  loadCart(); loadStats();
}

async function clearCart() {
  if (!confirm("Clear your entire cart?")) return;
  await fetch(`${API}/api/cart/clear`, { method: "POST" });
  showToast("Cart cleared.", "success");
  loadCart(); loadStats();
}

async function checkout() {
  const r = await fetch(`${API}/api/cart`);
  const d = await r.json();
  if (d.count === 0) { showToast("Your cart is empty!", "error"); return; }
  await fetch(`${API}/api/cart/clear`, { method: "POST" });
  showToast(`🎉 Order placed! Total: $${d.total.toFixed(2)}`, "success");
  loadCart(); loadStats();
}

function updateCartBadge() { loadStats(); }

// ── Wishlist ────────────────────────────────────────────────────
async function loadWishlist() {
  const r = await fetch(`${API}/api/wishlist`);
  const d = await r.json();
  updateBadge("wishlist-badge", d.count);
  wishlistIds = new Set(d.wishlist.map(p => p.id));

  const grid = document.getElementById("wishlist-grid");
  if (d.count === 0) {
    grid.innerHTML = `<div class="empty-state">💝 Your wishlist is empty. Heart a product to save it!</div>`;
    return;
  }
  renderProducts(d.wishlist, "wishlist-grid");
}

async function toggleWish(productId) {
  const r = await fetch(`${API}/api/wishlist/toggle`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ product_id: productId }),
  });
  const d = await r.json();
  showToast(d.message, "success");

  if (d.in_wishlist) { wishlistIds.add(productId); } 
  else               { wishlistIds.delete(productId); }

  // Update heart buttons on page
  document.querySelectorAll(`#wish-${productId}, #modal-wish-${productId}`).forEach(btn => {
    btn.textContent = d.in_wishlist ? "❤️" : "🤍";
    btn.classList.toggle("active", d.in_wishlist);
  });
  loadStats();
}

// ── Chat ────────────────────────────────────────────────────────
async function sendChat() {
  const input = document.getElementById("chat-input");
  const msg   = input.value.trim();
  if (!msg) return;
  input.value = "";

  appendChatMsg("user", msg);

  const r = await fetch(`${API}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message: msg }),
  });
  const d = await r.json();

  appendChatMsg("agent", d.message);
  if (d.products && d.products.length > 0) {
    appendChatProducts(d.products);
  }
  if (d.cart) {
    appendChatMsg("agent", `Your cart has ${d.cart.count} item(s) totalling $${d.cart.total.toFixed(2)}.`);
  }
}

function sendQuickChat(msg) {
  document.getElementById("chat-input").value = msg;
  sendChat();
}

function appendChatMsg(role, text) {
  const msgs = document.getElementById("chat-messages");
  const div  = document.createElement("div");
  div.className = `chat-msg ${role}`;
  div.innerHTML = `<div class="msg-bubble">${text}</div>`;
  msgs.appendChild(div);
  msgs.scrollTop = msgs.scrollHeight;
}

function appendChatProducts(products) {
  const msgs = document.getElementById("chat-messages");
  const wrap = document.createElement("div");
  wrap.className = "chat-msg agent";
  wrap.style.cssText = "flex-direction:column; align-items:flex-start";

  const inner = document.createElement("div");
  inner.style.cssText = "display:flex; gap:8px; flex-wrap:wrap; max-width:90%; margin-top:4px;";

  products.slice(0, 4).forEach(p => {
    const card = document.createElement("div");
    card.style.cssText = "background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:10px;cursor:pointer;width:130px;text-align:center;font-size:12px;";
    card.innerHTML = `<div style="font-size:30px">${p.image}</div>
      <div style="font-weight:600;margin:4px 0;line-height:1.2">${p.name.substring(0, 28)}…</div>
      <div style="color:var(--primary);font-weight:700">$${p.price.toFixed(2)}</div>`;
    card.onclick = () => openProduct(p.id);
    inner.appendChild(card);
  });

  wrap.appendChild(inner);
  msgs.appendChild(wrap);
  msgs.scrollTop = msgs.scrollHeight;
}

// ── Hero Search / Quick Search ──────────────────────────────────
function heroSearch() {
  const q = document.getElementById("hero-search-input").value.trim();
  if (!q) return;
  document.getElementById("search-input").value = q;
  showSection("products");
  loadProducts(q);
}

function quickSearch(term) {
  document.getElementById("search-input").value = "";
  document.getElementById("filter-category").value = term;
  showSection("products");
  filterProducts();
}

// ── Toast ───────────────────────────────────────────────────────
let toastTimer;
function showToast(msg, type = "") {
  const t = document.getElementById("toast");
  t.textContent = msg;
  t.className = `toast show ${type}`;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove("show"), 3000);
}

// ── Badge helper ────────────────────────────────────────────────
function updateBadge(id, count) {
  const el = document.getElementById(id);
  if (el) { el.textContent = count; el.style.display = count > 0 ? "inline-flex" : "none"; }
}
