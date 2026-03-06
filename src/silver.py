# src/silver.py

import pandas as pd
from database import get_connection


def load_silver():
    conn = get_connection()

    try:
        #  Check if bronze table exists
        cursor = conn.cursor()
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='bronze_crm_leads';
        """)
        table = cursor.fetchone()

        if table is None:
            print(" Bronze table not found. Please run bronze.py first.")
            conn.close()
            return

        #  Read bronze table
        df = pd.read_sql("SELECT * FROM bronze_crm_leads", conn)

        if df.empty:
            print(" Bronze table is empty.")
            conn.close()
            return

        # ===============================
        # Data Cleaning
        # ===============================

        # Standardize column names
        df.columns = df.columns.str.lower().str.strip()

        # Clean text columns safely
        text_columns = ['company_name', 'first_name', 'last_name', 'email']

        for col in text_columns:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip()

        if 'company_name' in df.columns:
            df['company_name'] = df['company_name'].str.title()

        if 'first_name' in df.columns:
            df['first_name'] = df['first_name'].str.title()

        if 'last_name' in df.columns:
            df['last_name'] = df['last_name'].str.title()

        if 'email' in df.columns:
            df['email'] = df['email'].str.lower()

        # Drop rows with essential missing values
        if 'company_name' in df.columns and 'email' in df.columns:
            df = df.dropna(subset=['company_name', 'email'])

        # Remove duplicates
        df = df.drop_duplicates()

        # Convert numeric columns safely
        numeric_columns = ['employee_size', 'followup_days']

        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')

        # ===============================
        # Save to Silver Layer
        # ===============================

        df.to_sql("silver_crm_leads", conn, if_exists="replace", index=False)

        conn.commit()
        conn.close()

        print(f" Silver layer loaded with {len(df)} rows.", flush=True)

    except Exception as e:
        print(" Error in Silver Layer:", e)
        conn.close()


if __name__ == "__main__":
    load_silver()