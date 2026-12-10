# AI-Based Multilingual Mass Communication & Public Awareness Management Platform

> **Infosys Enterprise Project**
> An enterprise-grade, full-stack platform engineered for automated, large-scale public awareness campaigns across multiple regional Indic languages via SMS, WhatsApp, IVR, and Web Portals.

---

## 🚀 Key Technologies & Stack

### Frontend
- **React.js (v18)** + **Vite**: Modern UI component framework.
- **Tailwind CSS**: Custom dark mode theme, glassmorphic styling system.
- **React Query (@tanstack/react-query)**: Server-state synchronization, caching, and background updating.
- **Recharts**: Data visualization charts for real-time reach velocity, delivery SLAs, and demographic breakdowns.
- **Lucide React**: Modern SVG icon library.

### Backend
- **FastAPI**: Asynchronous Python web framework with OpenAPI/Swagger docs.
- **PostgreSQL**: Primary transactional database.
- **SQLAlchemy (v2.0)**: Async ORM for robust database access and session pooling.
- **Alembic**: Database migrations and schema version management.
- **JWT Authentication & RBAC**: Passlib (Bcrypt) password hashing with OAuth2 Bearer role-based security (`ADMIN`, `CAMPAIGN_MANAGER`, `ANALYST`).
- **Redis & Celery**: In-memory cache and distributed task queue for async broadcast dispatching.

### AI Integration Layer (Prepared Service Interfaces)
- **OpenAI API Stub**: Contextual translation and text simplification interface.
- **AI4Bharat IndicTrans2 Stub**: Indic language translation engine contract.
- **HuggingFace Transformers Stub**: Open-source translation pipeline interface.

---

## 📁 Repository Architecture & Folder Structure

```
infosys-proj/
├── backend/
│   ├── alembic/              # Alembic database migration scripts & env.py
│   ├── alembic.ini           # Alembic configuration
│   └── app/
│       ├── api/              # API Route Handlers (Auth, Campaigns, Analytics, AI)
│       ├── auth/             # JWT, Password Hashing & RBAC Dependencies
│       ├── config/           # Pydantic Settings & Environment Configurations
│       ├── database/         # Async Engine, Session Maker & Base Model
│       ├── models/           # SQLAlchemy ORM Models (User, Campaign, Analytics)
│       ├── schemas/          # Pydantic Request & Response Validation Schemas
│       ├── services/         # Business Logic, Campaign Service & AI Service Stubs
│       ├── utils/            # Redis client, Celery Task Queue & Logger
│       └── main.py           # FastAPI Application Entrypoint
├── frontend/
│   ├── src/
│   │   ├── assets/           # Logos, SVGs, static assets
│   │   ├── components/       # Reusable components (Navbar, Sidebar, StatCard, CampaignModal)
│   │   ├── hooks/            # Custom React hooks (useAuth, useCampaigns, useAnalytics)
│   │   ├── layouts/          # DashboardLayout & AuthLayout
│   │   ├── pages/            # Page Views (Dashboard, Campaigns, CreateBroadcast, Analytics, Audience, Settings, Login)
│   │   ├── routes/           # React Router v6 & Protected Routes Guard
│   │   ├── services/         # Axios API Client & Module Services (auth, campaign, analytics, AI)
│   │   ├── App.jsx           # App wrapper with QueryClientProvider & Providers
│   │   ├── index.css         # Tailwind directives & Glassmorphic CSS design system
│   │   └── main.jsx          # React DOM Mount point
│   ├── index.html            # Entry HTML document
│   ├── package.json          # Frontend dependencies
│   ├── tailwind.config.js    # Tailwind configuration
│   └── vite.config.js        # Vite dev server configuration
├── .env.example              # Environment variables template
├── Dockerfile                # Multi-stage backend container configuration
├── Dockerfile.frontend       # Multi-stage frontend Nginx container build
├── docker-compose.yml        # Orchestration for Postgres, Redis, FastAPI, Celery & Frontend
├── package.json              # Workspace root package manifest
├── requirements.txt          # Python backend dependencies
└── README.md                 # Project documentation
```

---

## 🛠️ Quick Start & Local Setup Guide

### Method 1: Using Docker Compose (Recommended)

1. Clone or navigate to the repository directory:
   ```bash
   cd "infosys proj"
   ```
2. Copy environment file:
   ```bash
   cp .env.example .env
   ```
3. Spin up all services (PostgreSQL, Redis, FastAPI, Celery, React Frontend):
   ```bash
   docker-compose up --build -d
   ```
4. Access the web applications:
   - **Frontend UI**: [http://localhost:3000](http://localhost:3000)
   - **FastAPI OpenAPI Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
   - **FastAPI Health Check**: [http://localhost:8000/health](http://localhost:8000/health)

---

### Method 2: Manual Local Development Setup

#### 1. Backend Setup (FastAPI & PostgreSQL)

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env

# Run Alembic Database Migrations (ensure PostgreSQL is running)
alembic upgrade head

# Start FastAPI development server
uvicorn backend.app.main:app --reload --port 8000
```

#### 2. Celery Worker (Optional for Async Broadcast Queues)

```bash
celery -A backend.app.utils.celery_app worker --loglevel=info
```

#### 3. Frontend Setup (React & Tailwind CSS)

```bash
# Navigate to frontend folder or run from root
npm --prefix frontend install

# Start Vite React Dev Server
npm run dev
```

---

## 🔒 Default Admin Credentials (Demo Portal)
- **Email**: `admin@infosys.com`
- **Password**: `admin123`

---

## 🌐 API Documentation Endpoints
FastAPI automatically generates interactive OpenAPI documentation available at:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc UI**: `http://localhost:8000/redoc`

---

## 🛡️ License
Copyright © 2026 Infosys Public Awareness Management Platform. Enterprise Solution.
