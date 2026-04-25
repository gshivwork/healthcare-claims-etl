import psycopg2

conn = psycopg2.connect(
    host="localhost",
    port=5432,
    database="healthcare_claims",
    user="claims_admin",
    password="healthcare123"
)

cursor = conn.cursor()

print("=" * 80)
print("ELIQUIS (APIXABAN) COST ANALYSIS")
print("=" * 80)

cursor.execute("""
    SELECT 
        d.brand_name,
        d.generic_name,
        SUM(f.total_claims) as total_claims,
        SUM(f.total_30day_fills) as total_30day_fills,
        SUM(f.total_day_supply) as total_day_supply,
        SUM(f.total_drug_cost) as total_cost,
        SUM(f.total_beneficiaries) as total_patients,
        ROUND(SUM(f.total_drug_cost) / SUM(f.total_claims), 2) as cost_per_claim,
        ROUND(SUM(f.total_drug_cost) / NULLIF(SUM(f.total_30day_fills), 0), 2) as cost_per_30day_fill,
        ROUND(SUM(f.total_day_supply) / NULLIF(SUM(f.total_claims), 0), 2) as avg_days_per_claim
    FROM fact_prescriptions f
    JOIN dim_drug d ON f.drug_key = d.drug_key
    WHERE d.brand_name = 'Eliquis'
    GROUP BY d.brand_name, d.generic_name
""")

result = cursor.fetchone()

if result:
    print(f"\nBrand Name: {result[0]}")
    print(f"Generic Name: {result[1]}")
    print(f"\n{'Metric':<30} {'Value':>20}")
    print("-" * 50)
    print(f"{'Total Claims':<30} {result[2]:>20,}")
    print(f"{'Total 30-Day Fills':<30} {result[3]:>20,.0f}")
    print(f"{'Total Days Supply':<30} {result[4]:>20,}")
    print(f"{'Total Drug Cost':<30} ${result[5]:>19,.2f}")
    print(f"{'Total Patients':<30} {result[6]:>20,.0f}")
    print(f"\n{'Averages':<30} {'Value':>20}")
    print("-" * 50)
    print(f"{'Cost per Claim':<30} ${result[7]:>19,.2f}")
    print(f"{'Cost per 30-Day Fill':<30} ${result[8]:>19,.2f}")
    print(f"{'Avg Days per Claim':<30} {result[9]:>20,.2f}")

print("\n" + "=" * 80)
print("TOP 5 PRESCRIBERS OF ELIQUIS (by cost)")
print("=" * 80)

cursor.execute("""
    SELECT 
        p.last_org_name,
        p.first_name,
        p.city,
        p.state_code,
        p.prescriber_type,
        f.total_claims,
        f.total_drug_cost,
        ROUND(f.total_drug_cost / f.total_claims, 2) as cost_per_claim
    FROM fact_prescriptions f
    JOIN dim_prescriber p ON f.prescriber_key = p.prescriber_key
    JOIN dim_drug d ON f.drug_key = d.drug_key
    WHERE d.brand_name = 'Eliquis'
    ORDER BY f.total_drug_cost DESC
    LIMIT 5
""")

results = cursor.fetchall()
print(f"\n{'Prescriber':<40} {'City':<20} {'Type':<25} {'Claims':>8} {'Total Cost':>15} {'$/Claim':>10}")
print("-" * 130)
for row in results:
    prescriber = f"{row[0]}, {row[1] or ''}"[:40]
    print(f"{prescriber:<40} {row[2]:<20} {row[4]:<25} {row[5]:>8,} ${row[6]:>14,.2f} ${row[7]:>9,.2f}")

cursor.close()
conn.close()