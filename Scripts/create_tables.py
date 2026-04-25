import psycopg2

# Read SQL file
with open('sql/create_schema.sql', 'r') as f:
    sql_script = f.read()

# Connect and execute
try:
    conn = psycopg2.connect(
        host="localhost",
        port=5432,
        database="healthcare_claims",
        user="claims_admin",
        password="healthcare123"
    )
    
    cursor = conn.cursor()
    cursor.execute(sql_script)
    conn.commit()
    
    print("✅ Database schema created successfully!")
    
    # Verify tables
    cursor.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public'
        ORDER BY table_name;
    """)
    
    tables = cursor.fetchall()
    print(f"\n📊 Tables created ({len(tables)}):")
    for table in tables:
        print(f"  - {table[0]}")
    
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f"❌ Error: {e}")