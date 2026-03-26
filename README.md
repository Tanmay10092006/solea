# SOLEA — Luxury Footwear E-Commerce

A premium, minimal luxury shoe retail website built with Flask + SQLite.

## Stack
- **Backend**: Flask (Python), SQLite (via sqlite3 — no extra packages needed)
- **Frontend**: HTML, CSS (Flexbox/Grid), JavaScript
- **Templates**: Jinja2

## Setup & Run

```bash
# 1. Navigate to the project folder
cd solea

# 2. Install Flask (only dependency)
pip install flask

# 3. Run the app
python app.py
```

Open **http://localhost:5000** in your browser.

## Admin Access
- URL: http://localhost:5000/admin
- Email: `admin@solea.com`
- Password: `admin123`

## Features
| Feature | Details |
|---|---|
| Homepage | Hero section, featured products, categories, story split |
| Product Listing | Filter by category, search, 4-column grid |
| Product Detail | Image gallery, size selector, add to cart, accordion |
| Cart | Add / update / remove, live totals via JS |
| Auth | Login / Signup with hashed passwords |
| Checkout | Address form, order confirmation |
| Admin Panel | Add / edit / delete products, view orders |
| Responsive | Mobile + desktop layouts |

## Project Structure
```
solea/
├── app.py                  # Flask app + all routes
├── solea.db                # SQLite database (auto-created)
├── requirements.txt
├── templates/
│   ├── base.html           # Shared nav, footer, flash
│   ├── index.html          # Homepage
│   ├── products.html       # Product grid
│   ├── product_detail.html # Product page
│   ├── cart.html           # Cart
│   ├── login.html          # Login
│   ├── signup.html         # Sign up
│   ├── checkout.html       # Checkout
│   ├── order_success.html  # Confirmation
│   ├── admin.html          # Admin dashboard
│   └── admin_product_form.html
└── static/
    ├── css/main.css        # All styles (design system)
    └── js/main.js          # Nav, scroll reveal, interactions
```

## Design System
- **Fonts**: Cormorant Garamond (serif headings) + DM Sans (body)
- **Colors**: Off-white backgrounds, black text, muted gold accents
- **Philosophy**: Maximum whitespace, minimal elements, perfect execution
