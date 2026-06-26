# Quick Reference Guide

**Bhutan Rate Analysis System** - AI-Powered Tender Rate Analysis

---

## ⚡ 30-Second Start

```bash
git clone https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan.git
cd Rate-Analysis-for-Bhutan
docker-compose up  # That's it!
```

Visit `http://localhost` in your browser.

---

## 🎯 What This Does

Automatically calculates construction rates for Bhutan tenders by:
1. ✅ Looking up official BSR 2026 item codes
2. ✅ Retrieving LMC coefficients (labour, materials, machinery)
3. ✅ Fetching current market rates via AI (OpenAI/Claude)
4. ✅ Calculating final rate using BSR 2026 formulas
5. ✅ Showing detailed cost breakdown

**Result:** Accurate, competitive construction rates in Ngultrum (Nu.)

---

## 📋 Requirements

- Docker & Docker Compose (easiest)
- **OR** Python 3.9+ + Node.js 16+ (manual setup)
- OpenAI or Anthropic API key
- PostgreSQL 12+ (included in Docker)

---

## 🚀 Deployment Options

### Local Development
```bash
cd backend && python -m venv venv && source venv/bin/activate
pip install -r requirements.txt && cp .env.example .env
python -m app.main
```

### Docker (Recommended)
```bash
docker-compose up
```

### Cloud Platforms
- **AWS:** [See DEPLOYMENT.md](DEPLOYMENT.md#aws-deployment)
- **Azure:** [See DEPLOYMENT.md](DEPLOYMENT.md#azure-deployment)
- **DigitalOcean:** [See DEPLOYMENT.md](DEPLOYMENT.md#digitalocean-deployment)

---

## 🔑 API Keys Required

### OpenAI (Recommended)
```bash
OPENAI_API_KEY=sk-xxxxxxxxxxxxx
OPENAI_MODEL=gpt-4o
```

### Anthropic (Alternative)
```bash
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
ANTHROPIC_MODEL=claude-3-opus-20240229
```

[Get OpenAI API key](https://platform.openai.com/api-keys)  
[Get Anthropic API key](https://console.anthropic.com/)

---

## 📱 Main Features

| Feature | How to Use |
|---------|-----------|
| **Item Search** | Type item code or description → Auto-complete finds it |
| **Market Rates** | Click "Generate Market Rates" → AI fetches current prices |
| **Rate Analysis** | Click "Perform Rate Analysis" → See complete breakdown |
| **Override Rates** | Edit any rate in the generator before analyzing |
| **Export** | Print PDF or save to history |

---

## 📊 Rate Formula (BSR 2026)

```
Final Rate = Base Cost + Statutory Charges + CPOH

Where:
- Base = Labour + Material + Machinery costs
- Statutory = 5% tools + 5% lubrication + 5% wastage + 1% water
- CPOH = 10% Contractor Profit & Overhead

All in Bhutanese Ngultrum (Nu.)
```

---

## 🗂️ Supported Locations

- 🏔️ **Thimphu** (Western) - Capital
- 🏘️ **Phuentsholing** (Western) - Border town
- 🌳 **Gelephu** (Central) - Industrial zone
- 🏞️ **Samdrup Jongkhar** (Eastern) - Regional hub

---

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| [README.md](README.md) | Project overview & quick start |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System design & components |
| [DATABASE_SCHEMA.md](docs/DATABASE_SCHEMA.md) | Database structure |
| [DEPLOYMENT.md](DEPLOYMENT.md) | Cloud deployment guides |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to contribute |
| [API Docs](http://localhost:8000/docs) | Interactive API reference |

---

## 🔗 API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/items/search?search_term=EW-001` | Search items |
| GET | `/api/items/{code}?location_id=1` | Get item details |
| POST | `/api/market-rates/generate` | AI-generate rates |
| POST | `/api/analyze-rate` | Calculate rate |
| POST | `/api/rate-analysis/full` | Full automation |
| GET | `/docs` | Interactive API docs |

---

## 🛠️ Development

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m pytest  # Run tests
```

### Frontend
```bash
cd frontend
npm install
npm start       # Development
npm run build   # Production
```

---

## 🐛 Troubleshooting

### API Not Responding
```bash
docker-compose logs backend
docker-compose restart backend
```

### Database Connection Error
```bash
docker-compose logs database
# Check DATABASE_URL in .env
```

### Frontend Won't Load
```bash
# Clear cache: Ctrl+Shift+Delete (or Cmd+Shift+Delete)
# Check REACT_APP_API_URL in .env
```

### No API Key
```bash
# Get free API key:
# OpenAI: https://platform.openai.com/api-keys
# Add to .env: OPENAI_API_KEY=sk-xxxxx
docker-compose restart backend
```

---

## 📞 Support

- 🐛 **Issues:** [GitHub Issues](https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan/issues)
- 💬 **Questions:** [GitHub Discussions](https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan/discussions)
- 📖 **Docs:** [ARCHITECTURE.md](ARCHITECTURE.md)
- 📧 **Email:** support@example.com

---

## 📄 License

MIT License - Free to use, modify, and distribute.  
See [LICENSE](LICENSE) for details.

---

## 🎯 Common Tasks

### Update Item Database
```bash
# Add/import items from BSR 2026 CSV
# See docs/DATABASE_SCHEMA.md for table structure
```

### Export Analysis Report
```bash
# Current: Print to PDF (Ctrl+P)
# Coming: Direct Excel export
```

### Batch Analyze Items
```bash
POST /api/batch-analysis
{
  "item_codes": ["EW-001", "CC-001", "WW-001"],
  "location_id": 1
}
```

### View Analysis History
```bash
GET /api/analysis-history?limit=20
```

---

## 🚀 Production Checklist

- [ ] Set `ENVIRONMENT=production` in .env
- [ ] Set `DEBUG=False`
- [ ] Configure PostgreSQL (not SQLite)
- [ ] Setup SSL certificates
- [ ] Configure domain names
- [ ] Enable automated backups
- [ ] Setup monitoring/logging
- [ ] Create admin user
- [ ] Test backup restoration
- [ ] Document runbooks

See [DEPLOYMENT.md](DEPLOYMENT.md#production-checklist) for details.

---

## 🔐 Security

- ✅ All secrets in environment variables
- ✅ HTTPS/SSL enabled
- ✅ Database encrypted
- ✅ Rate limiting active
- ✅ Security headers configured
- ✅ No credentials in code

Report security issues to: security@example.com (not GitHub)

---

**Made for Bhutan's Construction Industry** 🏔️  
**v1.0.0** • MIT Licensed • [GitHub](https://github.com/Tiidee-Git/Rate-Analysis-for-Bhutan)
