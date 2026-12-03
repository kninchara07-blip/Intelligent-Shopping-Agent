# 🛍️ Intelligent Shopping Agent

A full-stack intelligent shopping assistant built with **Python**, **Flask**, and **Streamlit**.

---

## 🚀 Features

| Feature | Details |
|---|---|
| 🤖 AI Chat Agent | Natural language product search & recommendations |
| 🔍 Smart Search | Filter by category, brand, price, rating |
| 🛒 Cart Management | Add, remove, update quantities, checkout |
| ❤️ Wishlist | Save and manage favourite products |
| 🏷️ Deals Engine | Best value scoring algorithm |
| 📊 Dashboard | Product analytics and conversation history |
| 🌐 Dual UI | Flask Web App + Streamlit Interactive UI |

---

## 📁 Project Structure

```
├── app.py              # Flask backend + REST API
├── agent.py            # Shopping agent logic + product database
├── streamlit_app.py    # Streamlit interactive frontend
├── requirements.txt    # Python dependencies
├── templates/
│   └── index.html      # Flask HTML web interface
└── static/
    ├── css/style.css   # Styles
    └── js/app.js       # Frontend JavaScript
```

---

## ⚙️ Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the Flask backend (Terminal 1)
```bash
python app.py
```
Flask runs at: **http://localhost:5000**

### 3. Start Streamlit UI (Terminal 2)
```bash
streamlit run streamlit_app.py
```
Streamlit runs at: **http://localhost:8501**

---

## 🌐 URLs

| Interface | URL |
|---|---|
| Flask Web UI | http://localhost:5000 |
| Streamlit UI | http://localhost:8501 |
| REST API | http://localhost:5000/api |

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/products` | Search products (`?q=&category=&brand=&min_price=&max_price=&min_rating=&sort_by=`) |
| GET | `/api/products/<id>` | Product detail + recommendations |
| GET | `/api/categories` | All categories |
| GET | `/api/brands` | All brands |
| GET | `/api/deals` | Best value products |
| GET | `/api/recommendations` | Personalized recommendations |
| GET | `/api/cart` | Cart contents |
| POST | `/api/cart/add` | Add to cart `{product_id, quantity}` |
| POST | `/api/cart/remove` | Remove from cart `{product_id}` |
| POST | `/api/cart/update` | Update quantity `{product_id, quantity}` |
| POST | `/api/cart/clear` | Clear cart |
| GET | `/api/wishlist` | Wishlist contents |
| POST | `/api/wishlist/toggle` | Toggle wishlist `{product_id}` |
| POST | `/api/chat` | Chat with agent `{message}` |
| GET | `/api/chat/history` | Conversation history |
| GET | `/api/stats` | Summary statistics |

---

## 🛍️ Sample Chat Queries

- `"best headphones"` → Top-rated headphones
- `"budget under $200"` → Products under $200
- `"show my cart"` → Cart summary
- `"deals today"` → Best value picks
- `"recommend laptops"` → Laptop recommendations
- `"Electronics"` → Browse all electronics
