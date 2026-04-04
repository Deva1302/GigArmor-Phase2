# GigArmor Deployment Guide

## Deployment Options

### 🚀 Option 1: Vercel + Railway (Recommended)
**Best for**: Quick deployment, automatic scaling, free tier available

#### Frontend (Vercel)
1. **Push to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/yourusername/gigarmor.git
   git push -u origin main
   ```

2. **Deploy Frontend**:
   - Go to [vercel.com](https://vercel.com)
   - Import your GitHub repository
   - Set build settings:
     - **Framework**: Vite
     - **Root Directory**: `frontend`
     - **Build Command**: `npm run build`
     - **Output Directory**: `dist`

#### Backend (Railway)
1. **Deploy Backend**:
   - Go to [railway.app](https://railway.app)
   - Create new project from GitHub
   - Set root directory to `backend`
   - Add environment variables:
     ```
     MONGO_URI=your_mongodb_connection_string
     GIGARMOR_SECRET=your-secret-key-here
     PORT=8000
     ```

2. **Update Frontend API URL**:
   - Update `frontend/vite.config.js` proxy target to your Railway URL

---

### 🐳 Option 2: Docker + Any Cloud Provider
**Best for**: Full control, consistent environments

#### Create Docker Files

#### Backend Dockerfile
```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### Frontend Dockerfile
```dockerfile
FROM node:18-alpine as build

WORKDIR /app

# Copy package files
COPY package*.json ./
RUN npm ci

# Copy source code and build
COPY . .
RUN npm run build

# Production stage
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html

# Copy nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

#### Docker Compose
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - MONGO_URI=${MONGO_URI}
      - GIGARMOR_SECRET=${GIGARMOR_SECRET}
    depends_on:
      - mongodb

  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend

  mongodb:
    image: mongo:7
    ports:
      - "27017:27017"
    volumes:
      - mongodb_data:/data/db
    environment:
      - MONGO_INITDB_ROOT_USERNAME=admin
      - MONGO_INITDB_ROOT_PASSWORD=password

volumes:
  mongodb_data:
```

---

### ☁️ Option 3: AWS Deployment
**Best for**: Enterprise, scalability, full AWS ecosystem

#### Backend (AWS Lambda + API Gateway)
1. **Install Serverless Framework**:
   ```bash
   npm install -g serverless
   ```

2. **Create serverless.yml**:
   ```yaml
   service: gigarmor-backend
   
   provider:
     name: aws
     runtime: python3.12
     region: us-east-1
   
   functions:
     api:
       handler: main.handler
       events:
         - http:
             path: /{proxy+}
             method: ANY
             cors: true
   ```

#### Frontend (AWS S3 + CloudFront)
1. **Build and deploy**:
   ```bash
   cd frontend
   npm run build
   aws s3 sync dist/ s3://your-bucket-name
   ```

---

### 🌐 Option 4: Netlify + Heroku
**Best for**: Simple deployment, good free tiers

#### Frontend (Netlify)
1. **Build settings**:
   - Build command: `cd frontend && npm run build`
   - Publish directory: `frontend/dist`

#### Backend (Heroku)
1. **Create Procfile**:
   ```
   web: uvicorn main:app --host 0.0.0.0 --port $PORT
   ```

2. **Deploy**:
   ```bash
   heroku create gigarmor-backend
   git subtree push --prefix backend heroku main
   ```

---

## Pre-Deployment Checklist

### 1. Environment Variables
Create production environment files:

**Backend (.env.production)**:
```env
MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/gigarmor
GIGARMOR_SECRET=your-super-secret-production-key
ENVIRONMENT=production
```

**Frontend (.env.production)**:
```env
VITE_API_URL=https://your-backend-url.com
VITE_ENVIRONMENT=production
```

### 2. Security Updates
- [ ] Change default passwords
- [ ] Update JWT secret key
- [ ] Enable HTTPS
- [ ] Configure CORS for production domains
- [ ] Set up rate limiting

### 3. Database Setup
- [ ] Set up production MongoDB
- [ ] Configure database indexes
- [ ] Set up backup strategy
- [ ] Configure connection pooling

### 4. Performance Optimization
- [ ] Enable gzip compression
- [ ] Set up CDN for static assets
- [ ] Configure caching headers
- [ ] Optimize images and assets

---

## Quick Deploy Scripts

### Deploy to Vercel + Railway
```bash
# Frontend to Vercel
cd frontend
npx vercel --prod

# Backend to Railway
cd ../backend
railway login
railway new
railway up
```

### Deploy with Docker
```bash
# Build and run locally
docker-compose up --build

# Deploy to cloud
docker-compose -f docker-compose.prod.yml up -d
```

---

## Monitoring & Maintenance

### Health Checks
- Backend: `https://your-api.com/api/health`
- Frontend: Check if site loads properly

### Logging
- Set up application logging
- Monitor error rates
- Track API response times

### Backup Strategy
- Database backups (daily)
- Code repository backups
- Environment configuration backups

---

## Cost Estimates

### Free Tier Options
- **Vercel**: Free for personal projects
- **Railway**: $5/month after free tier
- **Netlify**: Free for personal projects
- **MongoDB Atlas**: Free tier (512MB)

### Paid Options
- **AWS**: ~$20-50/month (depending on usage)
- **Google Cloud**: ~$15-40/month
- **Azure**: ~$20-45/month

---

## Troubleshooting

### Common Issues
1. **CORS errors**: Update CORS settings in backend
2. **API not found**: Check proxy configuration
3. **Database connection**: Verify MongoDB URI
4. **Build failures**: Check Node.js/Python versions

### Debug Commands
```bash
# Check backend logs
railway logs

# Check frontend build
npm run build

# Test API locally
curl https://your-api.com/api/health
```