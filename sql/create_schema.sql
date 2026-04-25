-- Drop tables if they exist (for fresh starts)
DROP TABLE IF EXISTS fact_prescriptions CASCADE;
DROP TABLE IF EXISTS dim_prescriber CASCADE;
DROP TABLE IF EXISTS dim_drug CASCADE;
DROP TABLE IF EXISTS dim_date CASCADE;

-- Dimension: Prescriber
CREATE TABLE dim_prescriber (
    prescriber_key SERIAL PRIMARY KEY,
    npi BIGINT UNIQUE NOT NULL,
    last_org_name VARCHAR(255),
    first_name VARCHAR(255),
    city VARCHAR(100),
    state_code VARCHAR(2),
    state_fips VARCHAR(2),
    prescriber_type VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Dimension: Drug
CREATE TABLE dim_drug (
    drug_key SERIAL PRIMARY KEY,
    brand_name VARCHAR(255),
    generic_name VARCHAR(255),
    UNIQUE(brand_name, generic_name),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Dimension: Date
CREATE TABLE dim_date (
    date_key SERIAL PRIMARY KEY,
    year INT,
    quarter INT,
    month INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Fact Table: Prescriptions
CREATE TABLE fact_prescriptions (
    fact_key SERIAL PRIMARY KEY,
    prescriber_key INT REFERENCES dim_prescriber(prescriber_key),
    drug_key INT REFERENCES dim_drug(drug_key),
    date_key INT REFERENCES dim_date(date_key),
    total_claims INT,
    total_30day_fills NUMERIC,
    total_day_supply BIGINT,
    total_drug_cost NUMERIC(15,2),
    total_beneficiaries NUMERIC,
    ge65_claims NUMERIC,
    ge65_30day_fills NUMERIC,
    ge65_drug_cost NUMERIC(15,2),
    ge65_day_supply NUMERIC,
    ge65_beneficiaries NUMERIC,
    suppression_flag VARCHAR(10),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_prescriber_npi ON dim_prescriber(npi);
CREATE INDEX idx_fact_prescriber ON fact_prescriptions(prescriber_key);
CREATE INDEX idx_fact_drug ON fact_prescriptions(drug_key);
CREATE INDEX idx_fact_date ON fact_prescriptions(date_key);