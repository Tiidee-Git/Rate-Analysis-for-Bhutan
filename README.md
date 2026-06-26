# Bhutan Rate Analysis System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![React 18+](https://img.shields.io/badge/react-18%2B-61dafb.svg)](https://react.dev/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

An AI-driven web/desktop application for automating tender rate analysis in Bhutan. Combines official regulatory construction documents (BSR 2026, LMC 2026) with real-time market intelligence to generate accurate and competitive construction rates.

**🎯 Key Features:**
- ✅ **Official BSR 2026 Compliance** - Implements exact statutory formulas and charges
- ✅ **AI Market Intelligence** - OpenAI GPT-4o / Claude integration with web search
- ✅ **Real-time Rate Analysis** - Labour, material, and machinery cost calculations
- ✅ **Multi-Location Support** - Thimphu, Phuentsholing, Gelephu, Samdrup Jongkhar
- ✅ **Manual Override Capability** - User control over AI-generated rates
- ✅ **Rate Breakdown Reports** - Detailed component-wise cost analysis
- ✅ **Audit Trail** - Historical rate analysis records with version tracking

---

## 📋 Quick Links

- [System Architecture](#-system-architecture)
- [Quick Start](#-quick-start)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Deployment](#-deployment)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🏗️ System Architecture

The system consists of three main layers:

1. **Frontend Layer** (React.js + Tailwind CSS)
   - Item lookup with auto-complete search
   - Market rate generation interface
   - Rate breakdown visualization
   - Report export functionality

2. **Backend Layer** (Python FastAPI)
   - RESTful API endpoints
   - LMC coefficient management
   - Rate calculation engine (BSR 2026 formulas)
   - AI pricing service integration

3. **Data Layer**
   - PostgreSQL database (production)
   - SQLite database (development)
   - Market rate caching
   - Analysis history tracking

**See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed system design.**

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 16+
- PostgreSQL 12+ (or SQLite for development)
- OpenAI API key or Anthropic API key

### One-Command Setup

```bash
# Clone repository
git clone https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan.git
cd Rate-Analysis-for-Bhutan

# Backend
cd backend && python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys
python -m app.main

# Frontend (in another terminal)
cd frontend && npm install && cp .env.example .env
npm start
```

Visit **http://localhost:3000** 🎉

---

## 📦 Installation

### Backend Setup

```bash
cd backend

# Virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configuration
cp .env.example .env
# Edit .env with your settings

# Start API server
uvicorn app.main:app --reload --port 8000
```

**API Docs:** http://localhost:8000/docs

### Frontend Setup

```bash
cd frontend

# Dependencies
npm install

# Configuration
cp .env.example .env
# REACT_APP_API_URL=http://localhost:8000/api

# Development server
npm start
```

**App:** http://localhost:3000

---

## ⚙️ Configuration

### Backend Environment Variables

```env
# API
API_PORT=8000
ENVIRONMENT=production

# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/rate_analysis

# AI/LLM
OPENAI_API_KEY=sk-xxxxx
OPENAI_MODEL=gpt-4o
AI_PROVIDER=openai
```

### Frontend Environment Variables

```env
REACT_APP_API_URL=https://api.example.com/api
```

See `.env.example` files for complete configuration options.

---

## 🎯 Usage Guide

### Step 1: Location Selection
Choose from Bhutan's base towns for rate analysis

### Step 2: Item Search
Search for BSR item codes by:
- Item code (e.g., "EW-001")
- Description (e.g., "Earthwork")

### Step 3: Generate Market Rates
- **AI-Powered:** Automatically fetch current rates
- **Manual Input:** Override with custom rates

### Step 4: Analyze Rate
System calculates final rate using BSR 2026 formula:
```
Final Rate = (Labour + Material + Machinery + Statutory) × (1 + CPOH%)
```

### Step 5: Export Report
- Print PDF
- Export to Excel (coming soon)
- Save to history

---

## 🗄️ Database

**Database Tables:**
- `bsr_items` - Official item codes and descriptions
- `lmc_labour` - Labour coefficients
- `lmc_materials` - Material coefficients
- `lmc_machinery` - Machinery coefficients
- `rate_analyses` - Historical calculations
- `market_rates` - Current market pricing
- `locations` - Bhutan base towns

**See [DATABASE_SCHEMA.md](docs/DATABASE_SCHEMA.md) for complete schema.**

---

## 🚢 Deployment

### Docker

```bash
# Build image
docker build -t rate-analysis .

# Run container
docker run -p 8000:8000 -p 3000:3000 \
  -e OPENAI_API_KEY=sk-xxxxx \
  -e DATABASE_URL=postgresql://... \
  rate-analysis
```

### Cloud Platforms

- **AWS:** EC2/ECS + RDS + S3
- **Azure:** App Service + PostgreSQL
- **DigitalOcean:** App Platform

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed deployment guides.

---

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit changes: `git commit -am 'Add feature'`
4. Push branch: `git push origin feature/your-feature`
5. Submit a Pull Request

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## 📄 License

This project is licensed under the **MIT License** - see [LICENSE](LICENSE) for details.

---

## 💬 Support

- 📚 [Documentation](ARCHITECTURE.md)
- 🐛 [Report Issues](https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan/issues)
- 💡 [Feature Requests](https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan/issues)
- 💬 [Discussions](https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan/discussions)

---

## 🔒 Security

- Secrets in environment variables only
- PostgreSQL prepared statements
- CORS configuration
- Rate limiting (planned)
- JWT authentication (planned)

**Security Issues:** Please email instead of using issues tracker.

---

## 📈 Roadmap

- [ ] Mobile app (React Native)
- [ ] Batch analysis UI
- [ ] PDF/Excel export
- [ ] Rate trend analytics
- [ ] User authentication
- [ ] Multi-language support

---

**Made with ❤️ for Bhutan's Construction Industry**
