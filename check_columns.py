"""
Script to check actual column names in your Aurora PostgreSQL database.
Run this to see the exact column names, then we can fix the tools.
"""
import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "comptroller.c9k8ai6gyqod.us-east-2.rds.amazonaws.com")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "postgres")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "Postgres123!")

CONNECTION_STRING = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?sslmode=require"

engine = create_engine(CONNECTION_STRING)

print("=" * 60)
print("CHECKING ACTUAL COLUMN NAMES IN POSTGRESQL")
print("=" * 60)

# Get all tables
with engine.connect() as conn:
    tables_query = text("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public'
        ORDER BY table_name
    """)
    tables = [row[0] for row in conn.execute(tables_query)]
    
    print(f"\nFound {len(tables)} tables\n")
    
    # Check columns for key tables
    key_tables = ['unitdata', 'revenues', 'expenditures', 'fundbalances']
    
    for table in key_tables:
        if table in tables:
            print(f"\n{'='*50}")
            print(f"TABLE: {table}")
            print('='*50)
            
            # Get columns
            col_query = text(f"""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name = '{table}'
                ORDER BY ordinal_position
            """)
            columns = conn.execute(col_query).fetchall()
            
            print("Columns:")
            for col in columns:
                print(f"  - {col[0]} ({col[1]})")
            
            # Get sample data
            sample_query = text(f"SELECT * FROM {table} LIMIT 2")
            sample = conn.execute(sample_query).fetchall()
            
            if sample:
                print(f"\nSample row keys: {sample[0]._mapping.keys()}")
                print(f"Sample row 1: {dict(sample[0]._mapping)}")

print("\n" + "=" * 60)
print("DONE - Use the column names shown above in your queries")
print("=" * 60)