# Deployment Guide - Bhutan Rate Analysis System

This guide covers deployment to various cloud platforms and on-premises servers.

---

## Table of Contents

1. [Local Development](#local-development)
2. [Docker Deployment](#docker-deployment)
3. [AWS Deployment](#aws-deployment)
4. [Azure Deployment](#azure-deployment)
5. [DigitalOcean Deployment](#digitalocean-deployment)
6. [Heroku Deployment](#heroku-deployment)
7. [Production Checklist](#production-checklist)

---

## Local Development

### Quick Start

```bash
# Clone repository
git clone https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan.git
cd Rate-Analysis-for-Bhutan

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# Configure .env
# Update DATABASE_URL, API keys, etc.

# Start server
python -m app.main

# Frontend setup (new terminal)
cd frontend
npm install
cp .env.example .env
npm start
```

**Access:**
- Frontend: http://localhost:3000
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## Docker Deployment

### Prerequisites
- Docker 24.0+
- Docker Compose 2.0+

### Dockerfile

Create `Dockerfile` in project root:

```dockerfile
# Multi-stage build
FROM python:3.9-slim as builder

WORKDIR /app

# Backend dependencies
COPY backend/requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Frontend builder stage
FROM node:18-alpine as frontend-builder

WORKDIR /app/frontend
COPY frontend . 
RUN npm ci && npm run build

# Final stage
FROM python:3.9-slim

WORKDIR /app

# Copy Python dependencies
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH

# Copy application
COPY backend /app/backend
COPY frontend/build /app/frontend/build

EXPOSE 8000 3000

# Start both services
CMD ["sh", "-c", "python backend/app/main.py & npm serve frontend/build"]
```

### Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: ${DB_USER:-rate_user}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: ${DB_NAME:-rate_analysis}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U rate_user"]
      interval: 10s
      timeout: 5s
      retries: 5

  backend:
    build:
      context: .
      dockerfile: backend/Dockerfile
    environment:
      DATABASE_URL: postgresql://${DB_USER:-rate_user}:${DB_PASSWORD}@db:5432/${DB_NAME:-rate_analysis}
      OPENAI_API_KEY: ${OPENAI_API_KEY}
      ANTHROPIC_API_KEY: ${ANTHROPIC_API_KEY}
      ENVIRONMENT: production
    ports:
      - "8000:8000"
    depends_on:
      db:
        condition: service_healthy
    restart: always

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    environment:
      REACT_APP_API_URL: http://backend:8000/api
    ports:
      - "3000:3000"
    depends_on:
      - backend
    restart: always

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - frontend
      - backend

volumes:
  postgres_data:

networks:
  default:
    name: rate_analysis_network
```

### Build and Run

```bash
# Create .env file
cp .env.example .env
# Edit .env with your credentials

# Build images
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

---

## AWS Deployment

### Architecture
- **Frontend:** S3 + CloudFront
- **Backend:** EC2 or ECS
- **Database:** RDS PostgreSQL

### Steps

#### 1. Create RDS Database

```bash
# AWS Console or CLI
aws rds create-db-instance \
  --db-instance-identifier rate-analysis-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --engine-version 15 \
  --master-username admin \
  --master-user-password YourSecurePassword123
```

#### 2. Launch EC2 Instance

```bash
# Launch Ubuntu 22.04 instance (t3.small or larger)

# SSH into instance
ssh -i your-key.pem ubuntu@your-instance-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Clone repository
git clone https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan.git
cd Rate-Analysis-for-Bhutan

# Create .env
cp .env.example .env
# Edit .env with RDS endpoint and API keys

# Run Docker Compose
docker-compose up -d
```

#### 3. Setup S3 for Frontend

```bash
# Create S3 bucket
aws s3 mb s3://your-app-frontend

# Build frontend
cd frontend
npm install
npm run build

# Upload to S3
aws s3 sync build/ s3://your-app-frontend
```

#### 4. Setup CloudFront

```bash
# Create CloudFront distribution with S3 origin
# Point to your S3 bucket
# Use SSL certificate from ACM
```

#### 5. Setup Route 53

```bash
# Create DNS records
# api.example.com -> EC2 Elastic IP
# app.example.com -> CloudFront distribution
```

---

## Azure Deployment

### Prerequisites
- Azure CLI
- Azure subscription

### Steps

#### 1. Create Resource Group

```bash
az group create \
  --name rate-analysis-rg \
  --location eastasia
```

#### 2. Create PostgreSQL

```bash
az postgres server create \
  --resource-group rate-analysis-rg \
  --name rate-analysis-db \
  --location eastasia \
  --admin-user admin \
  --admin-password YourPassword123! \
  --sku-name B_Gen5_1
```

#### 3. Deploy Backend (App Service)

```bash
# Create App Service plan
az appservice plan create \
  --name rate-analysis-plan \
  --resource-group rate-analysis-rg \
  --sku B1 \
  --is-linux

# Create web app
az webapp create \
  --resource-group rate-analysis-rg \
  --plan rate-analysis-plan \
  --name rate-analysis-api \
  --runtime "python|3.9"

# Deploy code
cd backend
az webapp up \
  --resource-group rate-analysis-rg \
  --name rate-analysis-api \
  --runtime python:3.9
```

#### 4. Deploy Frontend (Static Web App)

```bash
az staticwebapp create \
  --name rate-analysis-app \
  --resource-group rate-analysis-rg \
  --source https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan \
  --branch main \
  --app-location "frontend" \
  --output-location "build"
```

---

## DigitalOcean Deployment

### Prerequisites
- DigitalOcean account
- doctl CLI

### Steps

#### 1. Create App Platform

```bash
# Create app.yaml
cat > app.yaml << EOF
name: rate-analysis
services:
- name: backend
  github:
    repo: Tiidee-Git/Rate-Analysis-for-Bhutan
    branch: main
  build_command: pip install -r requirements.txt
  run_command: python app/main.py
  envs:
  - key: DATABASE_URL
    scope: RUN_AND_BUILD_TIME
    value: ${DATABASE_URL}
  - key: OPENAI_API_KEY
    scope: RUN_AND_BUILD_TIME
    value: ${OPENAI_API_KEY}
  
- name: frontend
  github:
    repo: Tiidee-Git/Rate-Analysis-for-Bhutan
    branch: main
  build_command: npm run build
  source_dir: frontend
  envs:
  - key: REACT_APP_API_URL
    value: https://api.example.com/api

databases:
- name: rate-analysis-db
  engine: PG
  version: "15"
EOF

# Deploy
doctl apps create --spec app.yaml
```

---

## Heroku Deployment

### Prerequisites
- Heroku account
- Heroku CLI

### Steps

```bash
# Login
heroku login

# Create app
heroku create rate-analysis-bhutan

# Add PostgreSQL
heroku addons:create heroku-postgresql:standard-0

# Set config variables
heroku config:set OPENAI_API_KEY=sk-xxxxx
heroku config:set ANTHROPIC_API_KEY=sk-ant-xxxxx
heroku config:set ENVIRONMENT=production

# Create Procfile
echo "web: python backend/app/main.py" > Procfile

# Deploy
git push heroku main
```

---

## Production Checklist

### Security

- [ ] Set `DEBUG=False` in production
- [ ] Use strong database passwords
- [ ] Store secrets in environment variables
- [ ] Use HTTPS/SSL for all endpoints
- [ ] Enable CORS only for known domains
- [ ] Implement rate limiting
- [ ] Setup API authentication (JWT)
- [ ] Regular security audits
- [ ] Database backups enabled
- [ ] Log monitoring and alerts

### Performance

- [ ] Enable database connection pooling
- [ ] Setup Redis caching
- [ ] Use CDN for static assets
- [ ] Configure database indexes
- [ ] Enable compression (gzip)
- [ ] Monitor API response times
- [ ] Load testing performed
- [ ] Database query optimization

### Reliability

- [ ] Automated backups configured
- [ ] Health checks implemented
- [ ] Monitoring and alerts setup
- [ ] Error tracking (Sentry)
- [ ] Log aggregation (ELK, CloudWatch)
- [ ] Auto-scaling configured
- [ ] Failover strategy documented
- [ ] Disaster recovery plan

### Operations

- [ ] Database migrations automated
- [ ] CI/CD pipeline configured
- [ ] Staging environment available
- [ ] Documentation updated
- [ ] Support runbooks created
- [ ] Team trained on deployment
- [ ] Rollback procedure documented
- [ ] Incident response plan

---

## Monitoring & Maintenance

### Health Checks

```bash
# Backend health
curl https://api.example.com/health

# Frontend check
curl https://app.example.com
```

### Database Maintenance

```bash
# Backup
pg_dump rate_analysis > backup.sql

# Monitor connections
SELECT count(*) FROM pg_stat_activity;

# Analyze tables
ANALYZE;

# Vacuum
VACUUM ANALYZE;
```

### Log Monitoring

```bash
# Backend logs
docker logs container-id

# Frontend logs
browser console and CloudFront logs

# Database logs
RDS logs in AWS console
```

---

## Troubleshooting

### Common Issues

**Database Connection Failed:**
```bash
# Check database status
# Check security groups/firewall
# Verify DATABASE_URL format
# Test connection: psql $DATABASE_URL
```

**API Not Responding:**
```bash
# Check backend logs
docker logs backend

# Check if port is exposed
netstat -tuln | grep 8000

# Restart container
docker restart backend
```

**Frontend Not Loading:**
```bash
# Check REACT_APP_API_URL
# Clear browser cache
# Check browser console for errors
# Verify frontend build
```

---

## Support

- 📚 [Architecture Documentation](ARCHITECTURE.md)
- 🐛 [Report Issues](https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan/issues)
- 💬 [Discussions](https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan/discussions)
