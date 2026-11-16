# UniDesapego — Campus Circular Economy Marketplace

A modern, bilingual circular economy platform built for the **UNIFOR (University of Fortaleza)** campus community.
Developed for the Technical Challenge — Vortex Innovation Laboratory.

**Author:** Ana Luiza Dos Santos Souza (Computer Science — 3rd Semester)

[![React](https://img.shields.io/badge/Frontend-React%20%7C%20Vite%20%7C%20TailwindCSS-61DAFB?logo=react&logoColor=white)](https://vitejs.dev/)
[![Backend](https://img.shields.io/badge/Backend-Python%20%7C%20Flask%20%7C%20SQLAlchemy-3776AB?logo=python&logoColor=white)](https://flask.palletsprojects.com/)
[![Database](https://img.shields.io/badge/Database-PostgreSQL-336791?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Deploy](https://img.shields.io/badge/Deploy-Vercel%20%7C%20Render-black?logo=vercel&logoColor=white)](https://vercel.com/)
[![Bilingual](https://img.shields.io/badge/I18n-English%20%7C%20Portuguese-brightgreen)](#)

---

## 📌 Project Overview

**UniDesapego** is a university marketplace focused on sustainability and campus circular economy. It enables students to buy, sell, or donate study materials (Calculus textbooks, Arduino & robotics kits, laboratory coats, electronics, dorm furniture, and more).

By connecting freshmen and senior students directly within specific university campus blocks, it reduces educational costs, avoids waste, and promotes an active community exchange.

---

## ✨ Key Features

- **🌐 Bilingual Interface (EN / PT):** Built-in instant language switcher allowing recruiters and international visitors to navigate seamlessly in English or Portuguese.
- **🔄 Complete Circular Marketplace:** Dedicated categories for free donations (`Doações / Free Donations`) and affordable campus essentials.
- **🎓 Verified Student Badge:** Automatic verification for users registering with their institutional university email (`@unifor.br` / `@edu.unifor.br`).
- **📍 Campus Block Handover Points:** Real filtering by university blocks (Block N, Block T, Block D, Central Library, Student Center) to make physical item exchanges safe and immediate.
- **👁️ Atomic Real-time Views Counter:** Tracks listing engagement directly in PostgreSQL with an optimized view increment endpoint.
- **❤️ Favorites & Saved Items:** Synchronized favorites system with quick toggling and filtering.
- **💬 Direct WhatsApp Contact:** Instant pre-filled messaging generator specifying item title, price/donation status, and meeting location.
- **📱 Progressive Web App (PWA):** Native installation support via `manifest.json` and service worker caching for mobile and desktop devices.
- **🔒 Secure Authentication:** User registration, bcrypt password hashing, and profile lookup.

---

## 🛠️ Tech Stack & Architecture

### **Frontend**
- **Library & Build Tool:** React 18, Vite
- **Styling:** Tailwind CSS, responsive utility system with custom color palette
- **Icons:** Lucide React
- **Internationalization:** Custom lightweight React I18n context with persistence
- **Hosting:** Vercel

### **Backend**
- **Runtime & Framework:** Python 3.x, Flask, Flask-CORS
- **ORM & Data Mapping:** SQLAlchemy (Flask-SQLAlchemy)
- **Production Server:** Gunicorn WSGI
- **Database:** PostgreSQL (Hosted on cloud / Render)
- **Hosting:** Render Web Service
- **Monitoring & Keep-Alive:** UptimeRobot automated pings to prevent cloud cold starts

---

## 🚀 Getting Started Locally

### **Prerequisites**
- [Node.js](https://nodejs.org/) (v18+)
- [Python 3.10+](https://www.python.org/)
- [PostgreSQL](https://www.postgresql.org/) (or use SQLite local fallback)

### **1. Running the Backend (Python / Flask)**
```bash
# Navigate to backend directory
cd backend

# Create and activate virtual environment
# Windows:
python -m venv .venv
.\.venv\Scripts\activate
# macOS/Linux:
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables (optional for local postgres)
# set DATABASE_URL=postgresql://postgres:password@localhost:5432/unidesapego

# Run the API
python run.py
```
The API will be available at `http://localhost:5000` (Health check: `http://localhost:5000/api/health`).

### **2. Running the Frontend (React / Vite)**
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start Vite development server
npm run dev
```
Open your browser at `http://localhost:5173`.

---

## 📡 RESTful API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Service health status and database connectivity check |
| `GET` | `/api/products` | List products with query filters (`q`, `category`, `bloco`, `condition`, `sortBy`) |
| `POST` | `/api/products` | Create a new product listing linked to seller |
| `POST` | `/api/products/<id>/view` | Increment views count for a specific listing |
| `POST` | `/api/products/<id>/favorite` | Toggle favorite listing for authenticated user |
| `DELETE` | `/api/products/<id>` | Delete product listing |
| `POST` | `/api/auth/register` | Register new user with automatic student verification |
| `POST` | `/api/auth/login` | Authenticate user and return session profile |
| `GET` | `/api/auth/profile/<id>` | Retrieve seller profile and active listings |

---

## 🤖 GenAI Engineering Journal

In accordance with the challenge guidelines, Generative AI was leveraged as an interactive productivity and pair programming tool throughout the software development lifecycle, maintaining technical ownership and critical judgment over all generated code.

### **1. Tools Utilized**
- **Google Gemini:** Architectural design, resolving compilation errors, and structuring the PWA Service Worker.
- **Google AI Studio:** Initial layout ideation and foundational HTML/Tailwind wireframes based on a custom institutional color palette.
- **GitHub Copilot:** VS Code micro-assistant for boilerplate JSX, repetitive state hooks, and linting.

### **2. Prompt Engineering Strategy**
Sample prompts used during architectural refinement:
- *"Design a clean React component hierarchy for a campus marketplace called UniDesapego, including category filtering, condition tags, and WhatsApp handover integration."*
- *"Debug Render deployment crash: Gunicorn failing with OperationalError could not translate host name. How to isolate database startup safely and implement a robust health check?"*
- *"Refactor API requests to eliminate external heavyweight dependencies, replacing Axios with a zero-dependency native fetch client that mirrors the same method signature."*

### **3. Critical Technical Reflection**
AI proved to be an exceptional accelerator, but required constant curation and manual adaptation:
1. **Language & Architecture Translation:** Initial AI studio scaffolds generated generic TypeScript structures. Rather than blindly copying, I refactored the entire codebase into structured JavaScript/JSX, modularizing state and separating UI concerns.
2. **Visual Refinement:** To ensure authentic campus branding, iconography and brand assets were hand-crafted in Figma rather than relying on generic AI vector dumps.
3. **Infrastructure Resilience:** Navigating cloud free-tier limitations (Render cold starts and database timeouts) led to designing active health probes (`/api/health`) and external uptime monitoring (UptimeRobot).

---

## 🗺️ Project Roadmap & Milestones

- [x] Responsive UI/UX with custom campus color palette
- [x] Custom branding and logo created in Figma
- [x] Dynamic marketplace catalog with multi-criteria filtering
- [x] Bilingual Internationalization (English / Portuguese)
- [x] Native PWA configuration (`manifest.json` and Service Worker)
- [x] Relational Database modeling with PostgreSQL + SQLAlchemy
- [x] RESTful API endpoints in Python / Flask
- [x] Production deployment on Render (Backend) and Vercel (Frontend)
- [x] High-availability keep-alive monitoring via UptimeRobot

---

## 📄 License
Project developed for academic and technical evaluation purposes.
