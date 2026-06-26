# Bhutan Rate Analysis System - Architecture Overview

## 1. System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                          CLIENT LAYER                            │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │         React.js / Next.js Frontend Dashboard            │   │
│  │  ┌─────────────────┐  ┌──────────────────────────────┐  │   │
│  │  │  Item Lookup    │  │  Rate Breakdown & Analysis   │  │   │
│  │  │   Component     │  │       Display Table          │  │   │
│  │  └────────┬────────┘  └──────────────┬───────────────┘  │   │
│  │           │                          │                   │   │
│  │  ┌────────▼──────────────────────────▼──────────┐       │   │
│  │  │  Market Rate Generation Interface           │       │   │
│  │  │  (AI-Driven + Manual Override)              │       │   │
│  │  └────────────────────────────────────────────┘       │   │
│  └──────────────────────────────────────────────────────────┘   │
└──────────────┬────────────────────────────────────────────────┘
               │ REST API Calls (JSON)
┌──────────────▼────────────────────────────────────────────────┐
│                       API LAYER (FastAPI)                      │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  /api/items/{code}              GET item details        │  │
│  │  /api/lmc/{code}/{location}     GET LMC coefficients    │  │
│  │  /api/market-rates              AI-driven rate gen      │  │
│  │  /api/analyze-rate              Rate calculation        │  │
│  │  /api/rate-analysis             Full analysis engine    │  │
│  └──────────────────────────────────────────────────────────┘  │
└────┬──────────────┬──────────────┬────────────────┬────────────┘
     │              │              │                │
     ▼              ▼              ▼                ▼
┌──────────────┐ ┌──────────────┐ ┌──────────┐ ┌──────────────────┐
│  Database    │ │  LMC Data    │ │Rate Calc │ │ AI Pricing       │
│  (PostgreSQL/│ │  Service     │ │ Engine   │ │ Service          │
│  SQLite)     │ │  (BSR/LMC    │ │ (BSR     │ │ (OpenAI/Claude   │
│              │ │   mappings)  │ │ 2026     │ │ with Web Search) │
│ - BSR Items  │ │              │ │ formulas)│ │                  │
│ - LMC Data   │ └──────────────┘ └──────────┘ └──────────────────┘
│ - Analysis   │       │
│   History    │       │ (Coefficient lookup)
└──────────────┘       │
                       ▼
        ┌──────────────────────────────────┐
        │  External Market Data APIs       │
        │  (Future: Regional pricing DBs)  │
        └──────────────────────────────────┘
```

## 2. System Components

### 2.1 Frontend (React.js)
- **Item Lookup Component**: Auto-complete search for BSR item codes
- **Rate Breakdown Table**: Displays labour, materials, machinery with coefficients
- **Market Rate Generator**: AI integration with manual override capability
- **Final Rate Display**: Shows calculated rate with statutory charges

### 2.2 Backend (FastAPI)
- **Item Service**: Manages BSR item data retrieval
- **LMC Service**: Fetches Labour & Material Coefficients
- **Rate Calculator**: Implements BSR 2026 formulas
- **AI Pricing Service**: Interfaces with LLM APIs for market rates
- **Analysis Engine**: Orchestrates full rate analysis workflow

### 2.3 Database Schema
- **BSR Items**: Item codes, descriptions, units, classifications
- **LMC Coefficients**: Labour types, material types, machinery with coefficients
- **Locations**: Base towns (Thimphu, Phuentsholing, Gelephu, Samdrup Jongkhar)
- **Analysis Records**: Historical rate analyses for audit trail

### 2.4 AI Integration
- **Model**: OpenAI GPT-4o or Anthropic Claude (with function calling)
- **Capabilities**: Web search for current Bhutan market rates
- **Fallback**: Manual user input when AI estimates unavailable

## 3. Data Flow

```
User Input (Item Code + Location)
    ↓
Lookup Item Details from BSR database
    ↓
Fetch LMC Coefficients (labour, materials, machinery)
    ↓
AI Agent: Generate/Fetch Current Market Rates
    ↓
(Optional) User Override Market Rates
    ↓
Rate Calculation Engine:
  - For each component: Component Rate = Coefficient × Market Rate
  - Add 5% for hand tools, equipment, wastage
  - Add 1% for water charges
  - Add 10% for CPOH (Contractor Profit & Overhead)
  - Final Rate = Sum of all components + statutory charges
    ↓
Display Rate Breakdown & Final Analyzed Rate (Nu.)
    ↓
(Optional) Save Analysis to Database
```

## 4. BSR 2026 Rate Analysis Formula

```
TOTAL ANALYZED RATE = (Base Components + Statutory Charges) × (1 + CPOH%)

Where:
Base Components = Σ(Labour Cost + Material Cost + Machinery Cost)
  - Labour Cost = Labour Coefficient × Current Market Wage Rate (per day)
  - Material Cost = Material Coefficient × Current Market Material Rate
  - Machinery Cost = Machinery Coefficient × Equipment Rental/Depreciation Rate

Statutory Charges:
  - Hand Tools & Equipment = 5% of Labour Cost
  - Lubrication & Maintenance = 5% of Machinery Cost
  - Material Wastage = 5% on applicable materials
  - Water Charges = 1% of Total Base Cost
  - Contractor Profit & Overhead (CPOH) = 10% of Total (including statutory)
```

## 5. Technology Stack

| Layer | Technology | Justification |
|-------|-----------|---------------|
| Frontend | React.js + Tailwind CSS | Responsive UI, component reusability |
| Backend | Python FastAPI | Async support, excellent AI/ML integration |
| Database | PostgreSQL / SQLite | Robust relational schema for coefficients |
| AI | OpenAI GPT-4o / Claude | Web search, function calling, market intelligence |
| Authentication | JWT (optional) | Secure API endpoints |
| Deployment | Docker + GitHub Actions | Containerized, CI/CD ready |

## 6. Key Features

✅ **Item Code Auto-Lookup** - BSR 2026 codes with descriptions
✅ **LMC Coefficient Display** - Labour, material, machinery breakdown
✅ **AI Market Rate Generation** - Real-time pricing intelligence
✅ **Rate Calculation** - Automated BSR 2026 formulas with statutory charges
✅ **Manual Override** - User can adjust AI-suggested rates
✅ **Rate Breakdown Report** - Detailed component-wise analysis
✅ **Multi-Location Support** - Bhutan base towns (Thimphu, Phuentsholing, etc.)
✅ **Audit Trail** - Historical rate analysis records

## 7. Deployment & Scaling

- **Local Development**: Docker Compose for backend + frontend
- **Production**: Cloud deployment (AWS/GCP) with PostgreSQL
- **Scalability**: Stateless FastAPI backend, Redis caching for frequent lookups
- **CI/CD**: GitHub Actions for automated testing and deployment
