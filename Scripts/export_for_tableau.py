import psycopg2
import pandas as pd

conn = psycopg2.connect(
    host="localhost",
    port=5432,
    database="healthcare_claims",
    user="claims_admin",
    password="healthcare123"
)

print("=" * 60)
print("EXPORTING DATA FOR TABLEAU")
print("=" * 60)

# Export 1: Prescriber-Drug-Cost Summary (Main Analysis Table)
print("\n📊 Exporting prescriber-drug summary...")
query = """
    SELECT 
        p.npi,
        p.last_org_name,
        p.first_name,
        p.city,
        p.state_code,
        p.prescriber_type,
        d.brand_name,
        d.generic_name,
        f.total_claims,
        f.total_30day_fills,
        f.total_day_supply,
        f.total_drug_cost,
        f.total_beneficiaries,
        f.ge65_claims,
        f.ge65_drug_cost,
        f.suppression_flag,
        ROUND(f.total_drug_cost / NULLIF(f.total_claims, 0), 2) as cost_per_claim,
        ROUND(f.total_drug_cost / NULLIF(f.total_30day_fills, 0), 2) as cost_per_30day_fill
    FROM fact_prescriptions f
    JOIN dim_prescriber p ON f.prescriber_key = p.prescriber_key
    JOIN dim_drug d ON f.drug_key = d.drug_key
    WHERE f.total_drug_cost IS NOT NULL
"""

df_main = pd.read_sql(query, conn)
df_main.to_csv('data/warehouse/tableau_main_data.csv', index=False)
print(f"   ✅ Exported {len(df_main):,} records to tableau_main_data.csv")

# Export 2: Top Drugs Summary
print("\n💊 Exporting top drugs summary...")
query_drugs = """
    SELECT 
        d.brand_name,
        d.generic_name,
        COUNT(DISTINCT p.npi) as unique_prescribers,
        SUM(f.total_claims) as total_claims,
        SUM(f.total_drug_cost) as total_cost,
        SUM(f.total_beneficiaries) as total_patients,
        ROUND(AVG(f.total_drug_cost / NULLIF(f.total_claims, 0)), 2) as avg_cost_per_claim
    FROM fact_prescriptions f
    JOIN dim_prescriber p ON f.prescriber_key = p.prescriber_key
    JOIN dim_drug d ON f.drug_key = d.drug_key
    WHERE f.total_drug_cost IS NOT NULL
    GROUP BY d.brand_name, d.generic_name
    ORDER BY total_cost DESC
"""

df_drugs = pd.read_sql(query_drugs, conn)
df_drugs.to_csv('data/warehouse/tableau_drugs_summary.csv', index=False)
print(f"   ✅ Exported {len(df_drugs):,} drugs to tableau_drugs_summary.csv")

# Export 3: Prescriber Summary by State
print("\n📍 Exporting prescriber geographic summary...")
query_geo = """
    SELECT 
        p.state_code,
        p.prescriber_type,
        COUNT(DISTINCT p.npi) as prescriber_count,
        SUM(f.total_claims) as total_claims,
        SUM(f.total_drug_cost) as total_cost,
        ROUND(AVG(f.total_drug_cost / NULLIF(f.total_claims, 0)), 2) as avg_cost_per_claim
    FROM fact_prescriptions f
    JOIN dim_prescriber p ON f.prescriber_key = p.prescriber_key
    WHERE f.total_drug_cost IS NOT NULL
    GROUP BY p.state_code, p.prescriber_type
    ORDER BY total_cost DESC
"""

df_geo = pd.read_sql(query_geo, conn)
df_geo.to_csv('data/warehouse/tableau_geo_summary.csv', index=False)
print(f"   ✅ Exported {len(df_geo):,} state-specialty combos to tableau_geo_summary.csv")

conn.close()

print("\n" + "=" * 60)
print("EXPORT COMPLETE")
print("=" * 60)
print("\nFiles created in data/warehouse/:")
print("  - tableau_main_data.csv")
print("  - tableau_drugs_summary.csv")
print("  - tableau_geo_summary.csv")