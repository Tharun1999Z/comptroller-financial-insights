"""
Comptroller Data Upload Script
==============================
This script uploads all CSV files to Aurora PostgreSQL.

Prerequisites:
    pip install pandas psycopg2-binary sqlalchemy

Usage:
    1. Update the connection details below
    2. Run: python upload_to_aurora.py
"""

import pandas as pd
from sqlalchemy import create_engine
import os

# =============================================================================
# UPDATE THESE VALUES WITH YOUR AURORA DETAILS
# =============================================================================
DB_HOST = "comptroller.c9k8ai6gyqod.us-east-2.rds.amazonaws.com"  # Your endpoint
DB_PORT = "5432"
DB_NAME = "postgres"
DB_USER = "postgres"
DB_PASSWORD = "Postgres123!"  # Your password
# =============================================================================

def main():
    # Create connection string
    connection_string = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?sslmode=require"
    
    print("=" * 60)
    print("COMPTROLLER DATA UPLOAD TO AURORA POSTGRESQL")
    print("=" * 60)
    print(f"\nConnecting to: {DB_HOST}")
    
    try:
        engine = create_engine(connection_string)
        
        # Test connection
        with engine.connect() as conn:
            print("✅ Connected to Aurora PostgreSQL!\n")
        
        # Get all CSV files in comptroller_csvs directory
        csv_dir = 'comptroller_csvs'
        csv_files = [f for f in os.listdir(csv_dir) if f.endswith('.csv')]
        
        if not csv_files:
            print(f"❌ No CSV files found in {csv_dir} directory!")
            print("   Make sure the comptroller_csvs folder exists with CSV files.")
            return
        
        print(f"Found {len(csv_files)} CSV files to upload:\n")
        
        # Upload each CSV
        for csv_file in sorted(csv_files):
            table_name = csv_file.replace('.csv', '').lower()
            print(f"📤 Uploading {table_name}...", end=" ")
            
            try:
                # Read CSV with full path
                csv_path = os.path.join(csv_dir, csv_file)
                df = pd.read_csv(csv_path, low_memory=False)
                
                # Clean column names (lowercase, no spaces)
                df.columns = [c.lower().replace(' ', '_') for c in df.columns]
                
                # Upload to PostgreSQL
                df.to_sql(
                    table_name, 
                    engine, 
                    if_exists='replace',  # Replace if exists
                    index=False,
                    method='multi',  # Faster batch insert
                    chunksize=1000
                )
                
                print(f"✅ ({len(df):,} rows)")
                
            except Exception as e:
                print(f"❌ Error: {e}")
        
        print("\n" + "=" * 60)
        print("UPLOAD COMPLETE!")
        print("=" * 60)
        
        # Verify tables
        print("\nVerifying tables in database:")
        with engine.connect() as conn:
            result = conn.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
            tables = [row[0] for row in result]
            for table in sorted(tables):
                count_result = conn.execute(f"SELECT COUNT(*) FROM {table}")
                count = count_result.fetchone()[0]
                print(f"  ✓ {table}: {count:,} rows")
        
        print("\n🎉 All data uploaded successfully!")
        print(f"\nConnection string for your agent:")
        print(f"  {connection_string}")
        
    except Exception as e:
        print(f"\n❌ Connection failed: {e}")
        print("\nTroubleshooting:")


if __name__ == "__main__":
    main()