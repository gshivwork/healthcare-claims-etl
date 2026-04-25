import psycopg2

try:
    conn = psycopg2.connect(
        host="localhost",
        port=5432,
        database="healthcare_claims",
        user="claims_admin",
        password="healthcare123"
    )
    print("✅ Database connection successful!")
    conn.close()
except Exception as e:
    print(f"❌ Connection failed: {e}")