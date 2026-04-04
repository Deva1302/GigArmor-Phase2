# GigArmor – AI-Powered Income Protection for Delivery Partners (Phase 2)

GigArmor is an AI-driven parametric income-protection platform designed for food delivery partners working with platforms like Swiggy and Zomato.
Delivery riders depend on daily orders for income, but disruptions such as heavy rain, extreme heat, pollution alerts, traffic restrictions, or curfews can prevent them from working and cause sudden income loss.

GigArmor predicts disruption risk, calculates weekly protection plans, and automatically triggers payouts when verified events occur — without requiring manual claims.

## Phase 2 Milestone (Current Core Status)

We have successfully transitioned from a static UI prototype to a **fully integrated full-stack application**. The frontend and backend are now communicating dynamically, forming the foundation of our real-time disruption prediction and claims engine.

### Key Deliverables in Phase 2
- **Direct Frontend-Backend Integration**: The React (Vite) frontend is fully connected to the robust Python (FastAPI) backend.
- **Dynamic API Fetching**: Mock static data in the UI has been replaced with live API calls.
- **AI Models Pipeline**: Premium and risk models trained in Python are now exposed via internal services to the UI.
- **Dedicated Route Controllers**: Claims, policies, and worker data have dedicated sub-pages fetching individual states.
- **Database Preparation**: Transitioning from static models to schema-oriented Data (MongoDB).
- **Authentication Backbone**: Foundational architecture for secure JWT pathways.

## Problem & Solution
**Problem:** Delivery partners frequently lose income due to disruptions (heavy rainfall, extreme heat, pollution, curfews) where traditional insurance requires lengthy manual claims and doesn't cover simple hourly income loss.

**Solution:** GigArmor provides a parametric protection system that automatically compensates workers when disruption conditions are algorithmically met.

## Parametric Protection Logic
Claims are automatically triggered when:
1. **Worker Locational Verification** confirms presence in the affected zone.
2. **External API Source** (Weather/AQI) tracks disruption severity.
3. **Risk Engine** approves thresholds (e.g. Rainfall > 15mm/hr, AQI > 400).
4. No manual claim required.

## Core Features & Architecture

### Full Stack Tech Stack
- **Frontend**: React (Vite), JavaScript, HTML/CSS
- **Backend**: FastAPI (Python) - *High-performance asynchronous API*
- **AI Engine**: Python (scikit-learn/pandas for premium modeling)
- **Database**: MongoDB

### Core Feature Set
- **Weekly Risk Score & Coverage Simulator**
- **Automated Parametric Claims Engine**
- **Multi-Source Disruption Forecasting (Weather + AQI + Traffic)**
- **Worker Dashboards & Identity Summaries**

### Project Structure
```text
gigarmor/
├── frontend/             # React (Vite) Application
│   ├── src/pages/        # Worker, Policy, and Claims dashboards
│   ├── src/hooks/        # Dynamic API hooks (e.g. usePremium)
│   └── vite.config.js    # Local networking & Proxy configuration
├── backend/              # FastAPI Application
│   ├── api/              # Controller routes
│   ├── services/         # Core business logic (premium_service.py)
│   ├── ai/               # Risk models, AI premium calculators
│   └── database/         # Data queries
├── docs/                 # Architecture overview
└── README.md
```

## Adversarial Defense & Anti-Spoofing Strategy
To prevent coordinated fraud (e.g., GPS spoofing for automatic payouts):
- **Robust Verification Pipeline:** Claim flow relies on: GPS validation → Real API Weather/AQI check → Fraud Score Modeling.
- **AI Fraud Scoring:** Low score automatically approves, Medium delays for secondary checks, High flags the account.
- **Liquidity Protection:** Circuit breakers limit claims if simultaneous zone spikes exceed normal bounds or API behavior mismatch occurs.

## Getting Started

To run the full stack locally for Phase 2:

### 1. Backend Setup (FastAPI)
```bash
cd backend
# Install Python dependencies
pip install -r requirements.txt
# Run the FastAPI server natively
uvicorn main:app --reload --port 8000
```
*The backend API will run on `http://localhost:8000`.*

### 2. Frontend Setup (React/Vite)
```bash
cd frontend
# Install Node modules
npm install
# Run the Vite development server
npm run dev
```
*The React UI will run on `http://localhost:5173` and automatically proxies `/api` calls to the FastAPI backend.*

## Future Roadmap (Phase 3)
- Real Payment Gateways integration (Razorpay/UPI).
- Extensive gamification & micro-insurance bundling for safe driving behaviors.
- Deepening AI Fraud analysis.
- Live external Weather/AQI Data pipelines to trigger events automatically.

## Conclusion
GigArmor provides a scalable AI-based parametric protection system for delivery partners. Phase 2 successfully establishes the vital communication backbone between a fast React application, a stable FastAPI layer, and an intelligent Python AI core.
