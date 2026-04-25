import pandas as pd
import numpy as np
from datetime import datetime

def load_extracted_data():
    """Load the extracted pickle file"""
    print("📂 Loading extracted data...")
    df = pd.read_pickle('data/processed/extracted_claims.pkl')
    print(f"✅ Loaded {len(df):,} records\n")
    return df

def validate_data(df):
    """
    Data Quality Checks
    """
    print("=" * 60)
    print("DATA VALIDATION")
    print("=" * 60)
    
    initial_count = len(df)
    
    # Check 1: Remove records with missing critical fields
    print("\n1️⃣ Checking for missing critical fields...")
    critical_fields = ['Prscrbr_NPI', 'Brnd_Name', 'Gnrc_Name', 'Tot_Clms']
    
    for field in critical_fields:
        missing = df[field].isnull().sum()
        print(f"   {field}: {missing:,} missing")
    
    df_clean = df.dropna(subset=critical_fields)
    removed = initial_count - len(df_clean)
    print(f"   ❌ Removed {removed:,} records with missing critical data")
    
    # Check 2: Detect duplicates
    print("\n2️⃣ Checking for duplicates...")
    duplicates = df_clean.duplicated(subset=['Prscrbr_NPI', 'Brnd_Name', 'Gnrc_Name'])
    dup_count = duplicates.sum()
    print(f"   Found {dup_count:,} duplicate records")
    
    df_clean = df_clean[~duplicates]
    print(f"   ❌ Removed {dup_count:,} duplicates")
    
    # Check 3: Validate numeric fields
    print("\n3️⃣ Validating numeric fields...")
    df_clean['Tot_Drug_Cst'] = pd.to_numeric(df_clean['Tot_Drug_Cst'], errors='coerce')
    df_clean['Tot_Clms'] = pd.to_numeric(df_clean['Tot_Clms'], errors='coerce')
    
    # Remove negative costs (data errors)
    invalid_cost = (df_clean['Tot_Drug_Cst'] < 0) | (df_clean['Tot_Clms'] <= 0)
    invalid_count = invalid_cost.sum()
    df_clean = df_clean[~invalid_cost]
    print(f"   ❌ Removed {invalid_count:,} records with invalid costs/claims")
    
    print(f"\n✅ Validation complete: {len(df_clean):,} clean records")
    print(f"📊 Data quality: {len(df_clean)/initial_count*100:.2f}% passed validation")
    
    return df_clean

def transform_dimensions(df):
    """
    Create dimension tables
    """
    print("\n" + "=" * 60)
    print("DIMENSION TRANSFORMATION")
    print("=" * 60)
    
    # Dimension 1: Prescriber
    print("\n📋 Creating dim_prescriber...")
    dim_prescriber = df[[
        'Prscrbr_NPI', 
        'Prscrbr_Last_Org_Name', 
        'Prscrbr_First_Name',
        'Prscrbr_City',
        'Prscrbr_State_Abrvtn',
        'Prscrbr_State_FIPS',
        'Prscrbr_Type'
    ]].drop_duplicates(subset=['Prscrbr_NPI']).copy()
    
    dim_prescriber.columns = [
        'npi', 'last_org_name', 'first_name', 
        'city', 'state_code', 'state_fips', 'prescriber_type'
    ]
    
    dim_prescriber['prescriber_key'] = range(1, len(dim_prescriber) + 1)
    print(f"   ✅ {len(dim_prescriber):,} unique prescribers")
    
    # Dimension 2: Drug
    print("\n💊 Creating dim_drug...")
    dim_drug = df[[
        'Brnd_Name', 
        'Gnrc_Name'
    ]].drop_duplicates().copy()
    
    dim_drug.columns = ['brand_name', 'generic_name']
    dim_drug['drug_key'] = range(1, len(dim_drug) + 1)
    print(f"   ✅ {len(dim_drug):,} unique drugs")
    
    # Dimension 3: Date (2023 for this dataset)
    print("\n📅 Creating dim_date...")
    dim_date = pd.DataFrame([{
        'date_key': 1,
        'year': 2023,  
        'quarter': None,  
        'month': None    
    }])
    print(f"   ✅ Date dimension: {dim_date['year'].values[0]} (annual aggregate)")
    
    return dim_prescriber, dim_drug, dim_date

def transform_facts(df, dim_prescriber, dim_drug, dim_date):
    """
    Create fact table with foreign keys
    """
    print("\n" + "=" * 60)
    print("FACT TABLE TRANSFORMATION")
    print("=" * 60)
    
    print("\n🔗 Joining with dimensions...")
    
    # Merge with prescriber dimension
    fact = df.merge(
        dim_prescriber[['npi', 'prescriber_key']],
        left_on='Prscrbr_NPI',
        right_on='npi',
        how='left'
    )
    
    # Merge with drug dimension
    fact = fact.merge(
        dim_drug[['brand_name', 'generic_name', 'drug_key']],
        left_on=['Brnd_Name', 'Gnrc_Name'],
        right_on=['brand_name', 'generic_name'],
        how='left'
    )
    
    # Add date key (all records are 2023 Q1)
    fact['date_key'] = 1
    
    # Select and rename fact columns
    fact_prescriptions = fact[[
        'prescriber_key',
        'drug_key',
        'date_key',
        'Tot_Clms',
        'Tot_30day_Fills',
        'Tot_Day_Suply',
        'Tot_Drug_Cst',
        'Tot_Benes',
        'GE65_Tot_Clms',
        'GE65_Tot_30day_Fills',
        'GE65_Tot_Drug_Cst',
        'GE65_Tot_Day_Suply',
        'GE65_Tot_Benes',
        'GE65_Sprsn_Flag'
    ]].copy()
    
    fact_prescriptions.columns = [
        'prescriber_key', 'drug_key', 'date_key',
        'total_claims', 'total_30day_fills', 'total_day_supply',
        'total_drug_cost', 'total_beneficiaries',
        'ge65_claims', 'ge65_30day_fills', 'ge65_drug_cost',
        'ge65_day_supply', 'ge65_beneficiaries', 'suppression_flag'
    ]
    
    print(f"   ✅ {len(fact_prescriptions):,} fact records created")
    
    return fact_prescriptions

if __name__ == "__main__":
    print("=" * 60)
    print("TRANSFORMATION PHASE")
    print("=" * 60)
    
    # Load
    df = load_extracted_data()
    
    # Validate
    df_clean = validate_data(df)
    
    # Transform dimensions
    dim_prescriber, dim_drug, dim_date = transform_dimensions(df_clean)
    
    # Transform facts
    fact_prescriptions = transform_facts(df_clean, dim_prescriber, dim_drug, dim_date)
    
    # Save transformed data
    print("\n" + "=" * 60)
    print("SAVING TRANSFORMED DATA")
    print("=" * 60)
    
    dim_prescriber.to_pickle('data/processed/dim_prescriber.pkl')
    dim_drug.to_pickle('data/processed/dim_drug.pkl')
    dim_date.to_pickle('data/processed/dim_date.pkl')
    fact_prescriptions.to_pickle('data/processed/fact_prescriptions.pkl')
    
    print("✅ Saved dim_prescriber.pkl")
    print("✅ Saved dim_drug.pkl")
    print("✅ Saved dim_date.pkl")
    print("✅ Saved fact_prescriptions.pkl")
    
    print("\n" + "=" * 60)
    print("TRANSFORMATION COMPLETE")
    print("=" * 60)