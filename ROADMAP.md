# Development Roadmap & Technical Architecture Notes

This document contains engineering notes, architecture decisions, and workflow planning for the **UniDesapego** platform.

**Selected Tech Stack:** Python (Flask), React (Vite), PostgreSQL (SQLAlchemy), TailwindCSS.

---

## 🏗️ Repository Architecture

```text
unidesapego-unifor/
├── backend/                  # Python / Flask RESTful API
│   ├── app/
│   │   ├── models/           # SQLAlchemy Database Entities
│   │   │   ├── usuarios.py   # User accounts, student verification
│   │   │   ├── produto.py    # Marketplace listings, views counter
│   │   │   └── favorito.py   # User saved favorites junction table
│   │   ├── routes/           # RESTful Blueprints
│   │   │   ├── auth.py       # Login, register, profile
│   │   │   └── products.py   # Product CRUD, filters, views, favorites
│   │   └── database.py       # SQLAlchemy instance
│   ├── requirements.txt      # Python dependencies (Flask, psycopg2, Gunicorn)
│   └── run.py                # Server entrypoint & seed initialization
│
├── frontend/                 # React (Vite) Single Page Application
│   ├── public/               # Static assets & PWA manifest
│   ├── src/
│   │   ├── assets/           # Logos, illustrations
│   │   ├── components/       # Modular UI components
│   │   │   ├── Header.jsx    # Nav, search, bilingual switcher
│   │   │   ├── CategoryBar.jsx # Dynamic category chips
│   │   │   ├── FilterBar.jsx # Campus block, condition, sorting
│   │   │   ├── ItemCard.jsx  # Grid item card
│   │   │   ├── ItemListItem.jsx # List view row
│   │   │   ├── ItemDetailModal.jsx # Full item detail & WhatsApp contact
│   │   │   ├── NewItemModal.jsx # Item publication modal
│   │   │   ├── AuthModal.jsx # Login & registration modal
│   │   │   └── MobileBottomNav.jsx # Bottom mobile navigation
│   │   ├── i18n/             # Bilingual internationalization (EN / PT)
│   │   ├── services/         # API HTTP client & service layer
│   │   │   ├── api.js        # Zero-dependency native fetch client
│   │   │   ├── authService.js# Authentication methods
│   │   │   └── productService.js # Listings CRUD & analytics
│   │   ├── App.jsx           # Root layout & state manager
│   │   └── main.jsx          # React DOM entry point
│   └── package.json          # Frontend scripts and dependencies
│
└── README.md                 # Main English documentation
```

---

## 🎯 Implementation Phases

### Phase 1: Backend Foundation (Completed)
- [x] Set up Python virtual environment (`.venv`)
- [x] Configure Flask application factory and blueprints
- [x] Model PostgreSQL relational schema with SQLAlchemy (`usuarios`, `produtos`, `favoritos`)
- [x] Implement database seeding with sample campus listings
- [x] Add resilient database connectivity handler in `run.py` to prevent deploy crashes

### Phase 2: RESTful Endpoints & Data Contracts (Completed)
- [x] `POST /api/auth/register`: User creation with automatic `@unifor.br` verification
- [x] `POST /api/auth/login`: Credential validation and session delivery
- [x] `GET /api/products`: Full query filtering (`q`, `category`, `bloco`, `condition`, `sortBy`)
- [x] `POST /api/products`: Publish listing linked to seller
- [x] `POST /api/products/<id>/view`: Real-time atomic views incrementer
- [x] `POST /api/products/<id>/favorite`: Persistent user favorites toggling
- [x] `DELETE /api/products/<id>`: Delete product listing
- [x] `GET /api/health`: Health probe and database connectivity diagnostics

### Phase 3: Frontend Architecture & Services (Completed)
- [x] Vite + React single-page structure
- [x] Zero-dependency HTTP client (`services/api.js`) supporting environment variables (`VITE_API_URL`)
- [x] Service layers for products and authentication
- [x] Responsive layout with grid/list view switcher
- [x] Multi-criteria search and filter bars
- [x] Bilingual Internationalization system (English & Portuguese toggle)

### Phase 4: Production Deployment & Verification (Active)
- [x] Deploy Frontend to Vercel
- [x] Deploy Backend Web Service to Render (`gunicorn run:app`)
- [x] Wire up environment variables (`DATABASE_URL`, `VITE_API_URL`)
- [x] Configure UptimeRobot monitor to prevent free-tier sleep cycles
