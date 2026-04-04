# GigArmor Setup Guide

## Quick Start

### Option 1: Use the Start Script (Recommended)
Simply double-click `start.bat` to launch both backend and frontend automatically.

### Option 2: Manual Setup

#### Prerequisites
- Python 3.12+ installed
- Node.js 18+ installed
- npm installed

#### Backend Setup
```bash
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
.\venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000
```

#### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## Access Points

- **Frontend UI**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/api/health

## Default Login Credentials

### Admin User
- Email: `admin@gigarmor.com`
- Password: `admin123`

### Regular User
- Email: `user@gigarmor.com`
- Password: `user123`

## Features Working

✅ **Backend (FastAPI)**
- All API endpoints functional
- In-memory database with seeded data
- Authentication system
- Premium calculation engine
- Claims processing
- Fraud detection

✅ **Frontend (React/Vite)**
- User authentication
- Worker dashboard
- Policy management
- Claims tracking
- Premium calculator
- Admin panel

✅ **Integration**
- Frontend-backend communication
- API proxy configuration
- CORS properly configured

## Current Status

The application is fully functional with:
- In-memory storage (MongoDB disabled for easier setup)
- Heuristic premium calculation (ML models disabled for easier setup)
- All core features working
- Responsive UI
- Real-time data updates

## Troubleshooting

### Backend Issues
- Ensure Python 3.12+ is installed
- Check if port 8000 is available
- Verify virtual environment is activated

### Frontend Issues
- Ensure Node.js 18+ is installed
- Check if port 5173 is available
- Run `npm install` if dependencies are missing

### Connection Issues
- Ensure both backend and frontend are running
- Check firewall settings
- Verify proxy configuration in `frontend/vite.config.js`

## Next Steps

To enable advanced features:
1. **MongoDB**: Update connection string in `backend/.env`
2. **ML Models**: Install scikit-learn and train premium models
3. **External APIs**: Add weather and AQI API keys
4. **Payment Gateway**: Integrate Razorpay or similar