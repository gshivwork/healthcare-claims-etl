import pandas as pd
import json

print("=" * 60)
print("LOADING CMS MEDICARE PART D DATA")
print("=" * 60)

# Load the CSV
df = pd.read_csv('data/raw/cms_claims.csv')

print(f"\n✅ Loaded {len(df):,} records")
print(f"✅ Columns: {len(df.columns)}")

print("\n" + "=" * 60)
print("COLUMN NAMES")
print("=" * 60)
print(df.columns.tolist())

print("\n" + "=" * 60)
print("DATASET OVERVIEW")
print("=" * 60)
print(df.info())

print("\n" + "=" * 60)
print("FIRST 3 RECORDS")
print("=" * 60)
print(df.head(3))

print("\n" + "=" * 60)
print("MISSING DATA CHECK")
print("=" * 60)
missing = df.isnull().sum()
print(missing[missing > 0].sort_values(ascending=False))

print("\n" + "=" * 60)
print("BASIC STATS (Numeric Columns)")
print("=" * 60)
print(df.describe())

# Save first 1000 rows as JSON for quick testing
sample_json = df.head(1000).to_dict('records')
with open('data/raw/cms_claims_sample.json', 'w') as f:
    json.dump(sample_json, f, indent=2)

print("\n✅ Saved 1000-row sample as JSON for testing")