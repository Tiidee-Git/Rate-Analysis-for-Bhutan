# Database Schema - Bhutan Rate Analysis System

## Overview
PostgreSQL-based relational schema for managing BSR items, LMC coefficients, and analysis records.

## Database Diagram

```
┌────────────────────┐         ┌────────────────────┐
│   LOCATIONS        │         │   BSR_ITEMS        │
├────────────────────┤         ├────────────────────┤
│ id (PK)            │◄────────│ id (PK)            │
│ name               │         │ location_id (FK)   │
│ code               │         │ item_code          │
│ region             │         │ description        │
│ created_at         │         │ unit               │
│ updated_at         │         │ chapter            │
└────────────────────┘         │ created_at         │
                               │ updated_at         │
                               └────────────────────┘
                                       ▲
                                       │
                               ┌───────┴─────────┐
                               │                 │
                    ┌──────────────────┐  ┌──────────────────────┐
                    │   LMC_LABOUR     │  │  LMC_MATERIALS       │
                    ├──────────────────┤  ├──────────────────────┤
                    │ id (PK)          │  │ id (PK)              │
                    │ item_id (FK)     │  │ item_id (FK)         │
                    │ labour_type      │  │ material_type        │
                    │ quantity         │  │ quantity             │
                    │ unit             │  │ unit                 │
                    │ coefficient      │  │ coefficient          │
                    │ notes            │  │ unit_cost_base       │
                    │ created_at       │  │ notes                │
                    └──────────────────┘  │ created_at           │
                                          └──────────────────────┘
                    ┌──────────────────┐
                    │  LMC_MACHINERY   │
                    ├──────────────────┤
                    │ id (PK)          │
                    │ item_id (FK)     │
                    │ equipment_type   │
                    │ quantity         │
                    │ unit             │
                    │ coefficient      │
                    │ daily_rate_base  │
                    │ notes            │
                    │ created_at       │
                    └──────────────────┘

┌──────────────────────────┐
│  RATE_ANALYSES           │
├──────────────────────────┤
│ id (PK)                  │
│ item_id (FK)             │
│ location_id (FK)         │
│ labour_cost_total        │
│ material_cost_total      │
│ machinery_cost_total     │
│ statutory_charges        │
│ cpoh_amount              │
│ final_rate               │
│ rate_date                │
│ analysis_details (JSON)  │
│ created_at               │
│ updated_at               │
└──────────────────────────┘

┌──────────────────────────┐
│  MARKET_RATES            │
├──────────────────────────┤
│ id (PK)                  │
│ location_id (FK)         │
│ labour_type              │
│ daily_wage_rate          │
│ material_type            │
│ material_cost_per_unit   │
│ equipment_type           │
│ rental_rate_per_day      │
│ rate_date                │
│ source (AI/Manual)       │
│ created_at               │
│ updated_at               │
└──────────────────────────┘
```

## Table Definitions

### 1. LOCATIONS
```sql
CREATE TABLE locations (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    code VARCHAR(20) NOT NULL UNIQUE,
    region VARCHAR(100),
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sample data:
-- (1, 'Thimphu', 'TM', 'Western')
-- (2, 'Phuentsholing', 'PS', 'Western')
-- (3, 'Gelephu', 'GP', 'Central')
-- (4, 'Samdrup Jongkhar', 'SJ', 'Eastern')
```

### 2. BSR_ITEMS
```sql
CREATE TABLE bsr_items (
    id SERIAL PRIMARY KEY,
    item_code VARCHAR(50) NOT NULL UNIQUE,
    description TEXT NOT NULL,
    unit VARCHAR(20) NOT NULL,
    chapter VARCHAR(100),
    sub_section VARCHAR(100),
    location_id INTEGER REFERENCES locations(id),
    specification TEXT,
    remarks TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT item_code_format CHECK (item_code ~ '^[A-Z0-9\-]+$')
);

-- Indexes for fast lookup
CREATE INDEX idx_item_code ON bsr_items(item_code);
CREATE INDEX idx_chapter ON bsr_items(chapter);
CREATE INDEX idx_location_code ON bsr_items(location_id, item_code);
```

### 3. LMC_LABOUR
```sql
CREATE TABLE lmc_labour (
    id SERIAL PRIMARY KEY,
    item_id INTEGER NOT NULL REFERENCES bsr_items(id) ON DELETE CASCADE,
    labour_type VARCHAR(100) NOT NULL,
    -- labour_type examples: 'Skilled Labour (Mason)', 'Unskilled Labour', 'Supervisor'
    quantity DECIMAL(10, 4) NOT NULL,
    unit VARCHAR(20) DEFAULT 'per unit',
    coefficient DECIMAL(12, 6) NOT NULL,
    -- coefficient: ratio/proportion of labour needed per item unit
    base_wage_rate DECIMAL(12, 2),
    -- base_wage_rate: reference daily wage (will be updated from market rates)
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_item_labour ON lmc_labour(item_id);
```

### 4. LMC_MATERIALS
```sql
CREATE TABLE lmc_materials (
    id SERIAL PRIMARY KEY,
    item_id INTEGER NOT NULL REFERENCES bsr_items(id) ON DELETE CASCADE,
    material_type VARCHAR(100) NOT NULL,
    -- material_type examples: 'River Sand', 'Stone Aggregate (20mm)', 'Cement (OPC 53)', 'Timber (Sal)', 'Steel Rebar (16mm)'
    quantity DECIMAL(10, 4) NOT NULL,
    unit VARCHAR(20) NOT NULL,
    -- unit examples: 'm3', 'kg', 'nos', 'bags'
    coefficient DECIMAL(12, 6) NOT NULL,
    -- coefficient: quantity of material per item unit
    base_cost_per_unit DECIMAL(12, 2),
    -- base_cost_per_unit: reference price (will be updated from market rates)
    wastage_percentage DECIMAL(5, 2) DEFAULT 0,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_item_material ON lmc_materials(item_id);
```

### 5. LMC_MACHINERY
```sql
CREATE TABLE lmc_machinery (
    id SERIAL PRIMARY KEY,
    item_id INTEGER NOT NULL REFERENCES bsr_items(id) ON DELETE CASCADE,
    equipment_type VARCHAR(100) NOT NULL,
    -- equipment_type examples: 'Excavator (0.5 cum)', 'Concrete Mixer (0.4 cum)', 'Vibrator (Electric)', 'Compressor'
    quantity DECIMAL(10, 4) NOT NULL,
    unit VARCHAR(20) DEFAULT 'per unit',
    coefficient DECIMAL(12, 6) NOT NULL,
    -- coefficient: usage hours/days per item unit
    daily_rate_base DECIMAL(12, 2),
    -- daily_rate_base: reference rental rate (will be updated from market rates)
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_item_machinery ON lmc_machinery(item_id);
```

### 6. MARKET_RATES
```sql
CREATE TABLE market_rates (
    id SERIAL PRIMARY KEY,
    location_id INTEGER NOT NULL REFERENCES locations(id),
    rate_type VARCHAR(50) NOT NULL,
    -- rate_type: 'labour', 'material', 'machinery'
    category VARCHAR(100) NOT NULL,
    -- category: specific labour type / material type / equipment type
    current_rate DECIMAL(12, 2) NOT NULL,
    unit VARCHAR(20),
    rate_date DATE NOT NULL,
    source VARCHAR(50),
    -- source: 'AI_GENERATED', 'MANUAL_INPUT', 'MARKET_API'
    ai_confidence_score DECIMAL(5, 2),
    -- confidence score if generated by AI (0-100)
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(location_id, rate_type, category, rate_date)
);

CREATE INDEX idx_market_rates_location_date ON market_rates(location_id, rate_date DESC);
CREATE INDEX idx_market_rates_category ON market_rates(category);
```

### 7. RATE_ANALYSES
```sql
CREATE TABLE rate_analyses (
    id SERIAL PRIMARY KEY,
    item_id INTEGER NOT NULL REFERENCES bsr_items(id),
    location_id INTEGER NOT NULL REFERENCES locations(id),
    
    -- Component Costs
    labour_cost_total DECIMAL(14, 2) NOT NULL,
    material_cost_total DECIMAL(14, 2) NOT NULL,
    machinery_cost_total DECIMAL(14, 2) NOT NULL,
    base_cost_subtotal DECIMAL(14, 2) NOT NULL,
    
    -- Statutory Charges (BSR 2026 requirements)
    hand_tools_equipment_charge DECIMAL(14, 2),
    -- 5% on labour
    lubrication_maintenance_charge DECIMAL(14, 2),
    -- 5% on machinery
    material_wastage_charge DECIMAL(14, 2),
    -- 5% on materials
    water_charges DECIMAL(14, 2),
    -- 1% on base cost
    statutory_charges_total DECIMAL(14, 2) NOT NULL,
    
    -- Profit & Overhead
    cpoh_percentage DECIMAL(5, 2) DEFAULT 10,
    cpoh_amount DECIMAL(14, 2) NOT NULL,
    
    -- Final Rate
    final_rate_per_unit DECIMAL(14, 2) NOT NULL,
    
    -- Metadata
    rate_date DATE NOT NULL,
    analysis_details JSONB,
    -- Stores component breakdown for audit
    bsr_reference_rate DECIMAL(14, 2),
    variance_percentage DECIMAL(8, 2),
    -- Variance from official BSR rate
    user_id INTEGER,
    -- Future: for multi-user tracking
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_analysis_item_location ON rate_analyses(item_id, location_id);
CREATE INDEX idx_analysis_date ON rate_analyses(rate_date DESC);
```

## Sample Data Population

### Locations
```sql
INSERT INTO locations (name, code, region) VALUES
('Thimphu', 'TM', 'Western'),
('Phuentsholing', 'PS', 'Western'),
('Gelephu', 'GP', 'Central'),
('Samdrup Jongkhar', 'SJ', 'Eastern');
```

### BSR Items (Sample)
```sql
INSERT INTO bsr_items (item_code, description, unit, chapter) VALUES
('EW-001', 'Earthwork Excavation in ordinary soil upto 1.5m depth', 'm3', 'Earthwork'),
('CC-001', 'Providing and laying PCC 1:4:8 (M10) 100mm thick', 'm3', 'Concrete'),
('WW-001', 'Timber centering for soffit of slabs, beams, lintels including props', 'm2', 'Woodwork');
```

### LMC Labour (Sample)
```sql
INSERT INTO lmc_labour (item_id, labour_type, quantity, coefficient) VALUES
(1, 'Skilled Excavator Operator', 1, 0.3),
(1, 'Unskilled Labour', 1, 2.5),
(2, 'Skilled Concrete Finisher', 1, 0.8),
(2, 'Unskilled Labour', 1, 1.2);
```

## Database Optimization

- **Indexes**: Created on frequently queried columns (item_code, location_id, rate_date)
- **Partitioning**: Optional time-based partitioning for RATE_ANALYSES for large datasets
- **Caching**: Redis cache layer for frequently accessed coefficients
- **Connection Pooling**: Use SQLAlchemy with connection pooling in FastAPI

## Migration Strategy

Using Alembic for database migrations:
```bash
alembic init migrations
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head
```
