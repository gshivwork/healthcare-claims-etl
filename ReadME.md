# Healthcare Claims ETL & Reporting System

**End-to-end data pipeline processing 100K+ Medicare Part D prescription claims with dimensional modeling, data quality validation, and interactive Tableau dashboards.**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-316192.svg)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED.svg)](https://www.docker.com/)
[![Tableau](https://img.shields.io/badge/Tableau-Desktop-E97627.svg)](https://www.tableau.com/)

---

## 📊 Project Overview

Built a production-grade ETL pipeline that:
- Extracts semi-structured healthcare claims data from CMS public datasets
- Transforms through validation rules (duplicate detection, schema enforcement, cost validation)
- Loads into PostgreSQL data warehouse with dimensional star schema
- Generates interactive Tableau dashboards tracking $827M+ in drug costs

**Scale:** 100K records processed (scalable to 26.8M+ production dataset)

---

### Star Schema Design

**Dimensions:**
- `dim_prescriber` - Healthcare providers (NPI, name, location, specialty)
- `dim_drug` - Medications (brand/generic names)
- `dim_date` - Temporal dimension (year/quarter/month)

**Facts:**
- `fact_prescriptions` - Claims metrics (costs, claims count, beneficiaries)

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| **Language** | Python 3.8+ |
| **Data Processing** | Pandas, NumPy |
| **Database** | PostgreSQL 15 |
| **Containerization** | Docker |
| **Data Viz** | Tableau Desktop |
| **Version Control** | Git/GitHub |

**Python Libraries:**
- `pandas` - Data manipulation
- `psycopg2-binary` - PostgreSQL connectivity
- `sqlalchemy` - ORM and database abstraction
- `requests` - API data extraction

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Docker Desktop
- Tableau Desktop (for visualization)

### 1. Clone Repository
```bash
git clone https://github.com/YOUR_USERNAME/healthcare-claims-etl.git
cd healthcare-claims-etl
```

### 2. Set Up Python Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Start PostgreSQL Database
```bash
docker run -d \
  --name healthcare-db \
  -e POSTGRES_USER=claims_admin \
  -e POSTGRES_PASSWORD=healthcare123 \
  -e POSTGRES_DB=healthcare_claims \
  -p 5432:5432 \
  postgres:15-alpine
```

### 4. Download CMS Dataset
Visit [CMS Data Portal](https://data.cms.gov/) and download:
- **Dataset:** Medicare Part D Prescribers - by Provider and Drug
- **Format:** CSV
- **Save to:** `data/raw/cms_claims_sample.csv`

### 5. Run ETL Pipeline
```bash
# Create database schema
python scripts/create_tables.py

# Extract data (100K sample)
python scripts/extract.py

# Transform and validate
python scripts/transform.py

# Load into warehouse
python scripts/load.py

# Export for Tableau
python scripts/export_for_tableau.py
```

### 6. Open Tableau Dashboards
1. Open Tableau Desktop
2. Connect to data source: `data/warehouse/tableau_main_data.csv`
3. Explore pre-built dashboards (or build your own!)

---

## 📈 Key Insights

**From 100K claims analysis:**

- **$827M** total drug costs analyzed
- **Top 3 Drugs:** Eliquis ($58M), Ozempic ($38M), Jardiance ($35M)
- **4,280** unique prescribers across 50 states
- **1,397** unique drug combinations
- **Brand vs Generic:** Brand drugs show 400%+ cost premium

**Data Quality:**
- 100% validation pass rate (no critical field violations)
- 0 duplicates detected
- Cost-per-claim validation confirmed accurate pricing ($546/30-day fill avg)

---

## 📊 Sample Dashboards

### Executive Summary
- KPI cards (total cost, claims, prescribers, drugs)
- Top 10 drugs by cost
- Geographic heat map
- Prescriber specialty distribution

### Prescriber Analytics
- Top prescribers by total cost
- City-level cost analysis
- Specialty-based filtering

### Drug Cost Intelligence
- Brand vs generic comparison
- Most prescribed medications (treemap)
- Cost per claim distribution

---

## 🗂️ Project Structure
healthcare-claims-etl/
├── data/
│   ├── raw/              # Source CSV files (gitignored)
│   ├── processed/        # Transformed pickle files (gitignored)
│   └── warehouse/        # Tableau export CSVs (gitignored)
├── scripts/
│   ├── extract.py        # Data extraction logic
│   ├── transform.py      # Validation and transformation
│   ├── load.py           # Database loading
│   ├── create_tables.py  # Schema creation
│   └── export_for_tableau.py  # BI export
├── sql/
│   └── create_schema.sql # Star schema DDL
├── docs/
│   └── (documentation)
├── .gitignore
├── README.md
└── requirements.txt

---

## 🔍 ETL Pipeline Details

### Extract Phase
- Loads CMS CSV data (configurable sample size)
- Preserves NPI as string to handle leading zeros
- Memory-efficient processing with pandas

### Transform Phase
**Data Validation:**
- Missing critical fields check (NPI, drug names, claims count)
- Duplicate detection (provider-drug combinations)
- Numeric field validation (negative costs, zero claims)
- Achieved **100% data quality** on sample

**Dimensional Modeling:**
- De-duplicated prescriber dimension (4,280 unique)
- Drug dimension with brand/generic mapping (1,428 unique)
- Date dimension for temporal analysis

### Load Phase
- Batch insert optimization (1,000 records/batch)
- Foreign key relationship enforcement
- NULL handling for suppressed data
- **6.16 seconds** to load 100K fact records

---

## 💡 Interview Talking Points

**"What challenges did you face?"**
> Initial cost validation flagged Eliquis at $58M across 66K claims. Drilled down and discovered claims represent prescription transactions, not 30-day fills. Average claim was 45 days of supply (60-90 day bulk prescriptions common in Medicare Part D). Cost-per-30-day-fill of $546 aligned with market pricing, validating data integrity.

**"How is this scalable?"**
> Architected for production scale. Current 100K sample validates pipeline; full 26.8M CMS dataset loads in ~30 minutes. Chunk processing available for datasets exceeding memory. PostgreSQL star schema optimized with indexed foreign keys.

**"What business value does this provide?"**
> Identified $124M (15% of total costs) concentrated in 3 chronic disease medications, highlighting cost-control opportunities through generic substitution and formulary management. Geographic analysis revealed specialist clustering patterns useful for network optimization.

---

## 📝 Future Enhancements

- [ ] Automate CMS data download via API
- [ ] Implement incremental ETL for daily updates
- [ ] Add denial rate analysis (claims approval/rejection)
- [ ] Build predictive model for high-cost prescribers
- [ ] Deploy Tableau Server for stakeholder access
- [ ] Add dbt for transformation layer testing

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 👤 Author

**Gautam Shiv**  
MS Information Systems | University of Maryland  
[LinkedIn](https://www.linkedin.com/in/gautam-shiv/) 

---

## 🙏 Acknowledgments

- CMS Open Data Portal for public healthcare datasets
- PostgreSQL community for robust database engine
- Tableau for powerful visualization capabilities