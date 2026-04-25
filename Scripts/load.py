import pandas as pd
import psycopg2
from psycopg2.extras import execute_batch
from datetime import datetime

def get_db_connection():
    """Create database connection"""
    return psycopg2.connect(
        host="localhost",
        port=5432,
        database="healthcare_claims",
        user="claims_admin",
        password="healthcare123"
    )

def load_dimension_table(conn, table_name, df, columns):
    """
    Generic dimension loader with batch insert
    """
    cursor = conn.cursor()
    
    # Prepare insert statement
    cols = ', '.join(columns)
    placeholders = ', '.join(['%s'] * len(columns))
    insert_sql = f"INSERT INTO {table_name} ({cols}) VALUES ({placeholders})"
    
    # Prepare data
    data = [tuple(row) for row in df[columns].values]
    
    # Batch insert
    execute_batch(cursor, insert_sql, data, page_size=1000)
    conn.commit()
    
    print(f"   ✅ Inserted {len(data):,} records into {table_name}")
    
    cursor.close()

def load_fact_table(conn, df):
    """
    Load fact table with batch insert
    """
    cursor = conn.cursor()
    
    columns = [
        'prescriber_key', 'drug_key', 'date_key',
        'total_claims', 'total_30day_fills', 'total_day_supply',
        'total_drug_cost', 'total_beneficiaries',
        'ge65_claims', 'ge65_30day_fills', 'ge65_drug_cost',
        'ge65_day_supply', 'ge65_beneficiaries', 'suppression_flag'
    ]
    
    cols = ', '.join(columns)
    placeholders = ', '.join(['%s'] * len(columns))
    insert_sql = f"INSERT INTO fact_prescriptions ({cols}) VALUES ({placeholders})"
    
    # Prepare data (handle NaN/None values)
    data = []
    for _, row in df.iterrows():
        values = []
        for col in columns:
            val = row[col]
            # Convert NaN to None for SQL NULL
            if pd.isna(val):
                values.append(None)
            else:
                values.append(val)
        data.append(tuple(values))
    
    # Batch insert
    execute_batch(cursor, insert_sql, data, page_size=1000)
    conn.commit()
    
    print(f"   ✅ Inserted {len(data):,} records into fact_prescriptions")
    
    cursor.close()

def verify_load(conn):
    """
    Verify data loaded correctly
    """
    cursor = conn.cursor()
    
    print("\n" + "=" * 60)
    print("VERIFICATION")
    print("=" * 60)
    
    tables = [
        'dim_prescriber',
        'dim_drug', 
        'dim_date',
        'fact_prescriptions'
    ]
    
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"   {table}: {count:,} records")
    
    # Sample query: Top 5 drugs by total cost
    print("\n" + "=" * 60)
    print("SAMPLE QUERY: Top 5 Drugs by Total Cost")
    print("=" * 60)
    
    cursor.execute("""
        SELECT 
            d.brand_name,
            d.generic_name,
            SUM(f.total_drug_cost) as total_cost,
            SUM(f.total_claims) as total_claims
        FROM fact_prescriptions f
        JOIN dim_drug d ON f.drug_key = d.drug_key
        WHERE f.total_drug_cost IS NOT NULL
        GROUP BY d.brand_name, d.generic_name
        ORDER BY total_cost DESC
        LIMIT 5
    """)
    
    results = cursor.fetchall()
    print(f"\n{'Brand Name':<30} {'Generic Name':<30} {'Total Cost':>15} {'Claims':>10}")
    print("-" * 90)
    for row in results:
        print(f"{row[0]:<30} {row[1]:<30} ${row[2]:>14,.2f} {row[3]:>10,}")
    
    cursor.close()

if __name__ == "__main__":
    print("=" * 60)
    print("LOAD PHASE")
    print("=" * 60)
    
    start_time = datetime.now()
    
    try:
        # Connect to database
        print("\n🔌 Connecting to database...")
        conn = get_db_connection()
        print("   ✅ Connected")
        
        # Load pickled data
        print("\n📂 Loading transformed data...")
        dim_prescriber = pd.read_pickle('data/processed/dim_prescriber.pkl')
        dim_drug = pd.read_pickle('data/processed/dim_drug.pkl')
        dim_date = pd.read_pickle('data/processed/dim_date.pkl')
        fact_prescriptions = pd.read_pickle('data/processed/fact_prescriptions.pkl')
        print("   ✅ Loaded all pickle files")
        
        # Load dimensions first (facts depend on them)
        print("\n" + "=" * 60)
        print("LOADING DIMENSIONS")
        print("=" * 60)
        
        print("\n📋 Loading dim_prescriber...")
        load_dimension_table(
            conn, 
            'dim_prescriber', 
            dim_prescriber,
            ['npi', 'last_org_name', 'first_name', 'city', 
             'state_code', 'state_fips', 'prescriber_type']
        )
        
        print("\n💊 Loading dim_drug...")
        load_dimension_table(
            conn,
            'dim_drug',
            dim_drug,
            ['brand_name', 'generic_name']
        )
        
        print("\n📅 Loading dim_date...")
        load_dimension_table(
            conn,
            'dim_date',
            dim_date,
            ['year', 'quarter', 'month']
        )
        
        # Load fact table
        print("\n" + "=" * 60)
        print("LOADING FACT TABLE")
        print("=" * 60)
        
        print("\n📊 Loading fact_prescriptions...")
        load_fact_table(conn, fact_prescriptions)
        
        # Verify
        verify_load(conn)
        
        # Close connection
        conn.close()
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        print("\n" + "=" * 60)
        print("LOAD COMPLETE")
        print("=" * 60)
        print(f"⏱️  Duration: {duration:.2f} seconds")
        print(f"🎉 Data warehouse ready for analysis!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()