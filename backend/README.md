# GigArmor Backend

FastAPI backend for the GigArmor parametric insurance platform for gig workers.

## Architecture

```
gigarmor_backend/
├── main.py               # FastAPI app — CORS, routers, lifespan seeding
├── dependencies.py       # Auth guard (get_current_user, require_admin)
├── requirements.txt
│
├── db/
│   ├── store.py          # In-memory dict store (swap for SQLAlchemy/Mongo)
│   └── seed.py           # Demo data seeded on startup
│
├── models/               # Pydantic request/response schemas
│   ├── auth.py
│   ├── workers.py
│   ├── policies.py
│   ├── claims.py
│   ├── triggers.py
│   └── premium.py
│
├── services/             # Business logic (pure functions, no HTTP)
│   ├── auth_service.py   # bcrypt + JWT (HS256)
│   ├── premium_service.py# ML premium calculator
│   └── fraud_service.py  # GPS / cluster / speed anomaly scoring
│
└── routers/              # One file per domain
    ├── auth.py           # POST /login, /register, /logout, GET /me
    ├── workers.py        # POST /register, GET /me, PATCH /me, GET / (admin)
    ├── policies.py       # GET /mine, /mine/payouts, POST, PATCH
    ├── triggers.py       # GET /, GET /{id}, POST /simulate
    ├── claims.py         # GET /mine, POST, POST /zero-touch-demo, PATCH /{id}/status
    ├── premium.py        # POST /calculate, GET /factors
    └── admin.py          # GET /metrics, /zones/heatmap, /fraud-flags, /summary
```

## Quick Start

### 1. Install dependencies

```bash
cd gigarmor_backend
python3 -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Start the server

```bash
uvicorn main:app --reload --port 8000
```

Visit **http://localhost:8000/docs** for the interactive Swagger UI.

### 3. Start the frontend

```bash
cd GigArmor_Frontend_React-main
echo "VITE_API_URL=http://localhost:8000/api" > .env
npm install
npm run dev
```

## Demo Credentials

| Role  | Email                  | Password  |
|-------|------------------------|-----------|
| Admin | admin@gigarmor.com     | admin123  |
| User  | user@gigarmor.com      | user123   |

## API Endpoints

### Auth
| Method | Path                | Auth? | Description            |
|--------|---------------------|-------|------------------------|
| POST   | /api/auth/login     | ✗     | Login → JWT token      |
| POST   | /api/auth/register  | ✗     | Create user account    |
| GET    | /api/auth/me        | ✓     | Current user info      |
| POST   | /api/auth/logout    | ✓     | Invalidate client token|

### Workers
| Method | Path                    | Auth?  | Description                        |
|--------|-------------------------|--------|------------------------------------|
| GET    | /api/workers/zones      | ✓      | All coverage zones                 |
| POST   | /api/workers/register   | ✓ user | Complete 5-step onboarding         |
| GET    | /api/workers/me         | ✓ user | My worker profile                  |
| PATCH  | /api/workers/me         | ✓ user | Update profile                     |
| GET    | /api/workers            | ✓ admin| All workers                        |

### Policies
| Method | Path                         | Auth?  | Description              |
|--------|------------------------------|--------|--------------------------|
| GET    | /api/policies/mine           | ✓ user | Active policy            |
| GET    | /api/policies/mine/payouts   | ✓ user | Claim/payout history     |
| POST   | /api/policies                | ✓      | Create policy            |
| PATCH  | /api/policies/{id}           | ✓      | Update policy            |

### Triggers
| Method | Path                    | Auth? | Description                    |
|--------|-------------------------|-------|--------------------------------|
| GET    | /api/triggers           | ✓     | All trigger states             |
| GET    | /api/triggers/{id}      | ✓     | Single trigger                 |
| POST   | /api/triggers/simulate  | ✓     | Fire a trigger simulation      |

### Claims
| Method | Path                         | Auth?  | Description                  |
|--------|------------------------------|--------|------------------------------|
| GET    | /api/claims/mine             | ✓ user | My claims                    |
| POST   | /api/claims                  | ✓      | Create claim                 |
| POST   | /api/claims/zero-touch-demo  | ✓      | Animated pipeline demo       |
| PATCH  | /api/claims/{id}/status      | ✓ admin| Approve / pay / flag         |

### Premium (ML Calculator)
| Method | Path                    | Auth? | Description                         |
|--------|-------------------------|-------|-------------------------------------|
| POST   | /api/premium/calculate  | ✓     | Calculate premium from factors      |
| GET    | /api/premium/factors    | ✓     | Factor definitions                  |

### Admin
| Method | Path                         | Auth?  | Description                   |
|--------|------------------------------|--------|-------------------------------|
| GET    | /api/admin/metrics           | ✓ admin| 5-panel metrics dashboard      |
| GET    | /api/admin/zones/heatmap     | ✓ admin| Zone risk heatmap data         |
| GET    | /api/admin/fraud-flags       | ✓ admin| Fraud review table             |
| PATCH  | /api/admin/fraud-flags/{id}  | ✓ admin| Update flag status             |
| GET    | /api/admin/summary           | ✓ admin| All admin data in one call     |

## Environment Variables

| Variable          | Default                        | Description            |
|-------------------|--------------------------------|------------------------|
| GIGARMOR_SECRET   | gigarmor-dev-secret-...        | JWT signing key        |
| VITE_API_URL      | http://localhost:8000/api      | Frontend API base URL  |

## Moving to a Real Database

The `db/store.py` module exposes plain Python dicts. To swap in SQLAlchemy:
1. Add `sqlalchemy` and an async driver (`asyncpg` / `aiosqlite`) to requirements.
2. Create `db/database.py` with engine + session factory.
3. Convert model dicts to SQLAlchemy ORM models.
4. Replace `store.users.get(id)` calls with `session.get(User, id)`.
No router code changes required.
