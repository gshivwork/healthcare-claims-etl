import pandas as pd
import json

def extract_claims_data(sample_size=100000):
    """
    Extract claims data from CSV
    Use sample for development, full dataset for production
    """
    print("=" * 60)
    print("EXTRACTION PHASE")
    print("=" * 60)
    
    print(f"\n📥 Loading {sample_size:,} records from CSV...")
    
    # Load sample (change nrows=None for full dataset)
    df = pd.read_csv(
        'data/raw/cms_claims.csv',
        nrows=sample_size,
        dtype={
            'Prscrbr_NPI': str,  # Keep as string to preserve leading zeros
            'Prscrbr_State_FIPS': str
        }
    )
    
    print(f"✅ Loaded {len(df):,} records")
    print(f"✅ Columns: {len(df.columns)}")
    
    # Save extracted data
    df.to_pickle('data/processed/extracted_claims.pkl')
    print(f"✅ Saved to data/processed/extracted_claims.pkl")
    
    return df

if __name__ == "__main__":
    df = extract_claims_data(sample_size=100000)
    print("\n" + "=" * 60)
    print("EXTRACTION COMPLETE")
    print("=" * 60)
    print(f"Records: {len(df):,}")
    print(f"Memory: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")