# src/gold.py

import pandas as pd
from database import get_connection


def load_gold():
    conn = get_connection()

    try:
        # ----------------------------------------
        # Check if silver table exists
        # ----------------------------------------
        cursor = conn.cursor()
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='silver_crm_leads';
        """)
        table = cursor.fetchone()

        if table is None:
            print(" Silver table not found. Please run silver.py first.")
            conn.close()
            return

        # ----------------------------------------
        # Read silver table
        # ----------------------------------------
        df = pd.read_sql("SELECT * FROM silver_crm_leads", conn)

        if df.empty:
            print(" Silver table is empty.")
            conn.close()
            return

        # Standardize column names
        df.columns = df.columns.str.lower().str.strip()

        # ========================================
        # KPI SUMMARY (FOR DASHBOARD CARDS)
        # ========================================

        total_leads = len(df)

        won_deals = 0
        lost_deals = 0

        if 'funnel_stage' in df.columns:
            won_deals = len(df[df['funnel_stage'].str.lower().isin(['won', 'converted', 'closed won'])])
            lost_deals = len(df[df['funnel_stage'].str.lower().isin(['lost', 'closed lost'])])

        open_leads = total_leads - won_deals - lost_deals

        conversion_rate = 0
        if total_leads > 0:
            conversion_rate = round((won_deals / total_leads) * 100, 2)

        kpi_df = pd.DataFrame({
            "total_leads": [total_leads],
            "open_leads": [open_leads],
            "won_deals": [won_deals],
            "lost_deals": [lost_deals],
            "conversion_rate_percent": [conversion_rate]
        })

        kpi_df.to_sql(
            "gold_kpi_summary",
            conn,
            if_exists="replace",
            index=False
        )

        print("\n KPI Summary:")
        print(kpi_df)

        # ========================================
        # Leads per Country
        # ========================================

        if 'country' in df.columns and 'email' in df.columns:
            leads_per_country = (
                df.groupby('country')['email']
                .count()
                .reset_index(name='leads_count')
            )

            leads_per_country.to_sql(
                "gold_leads_per_country",
                conn,
                if_exists="replace",
                index=False
            )

        # ========================================
        # Leads per Funnel Stage
        # ========================================

        if 'funnel_stage' in df.columns and 'email' in df.columns:
            leads_per_stage = (
                df.groupby('funnel_stage')['email']
                .count()
                .reset_index(name='leads_count')
            )

            leads_per_stage.to_sql(
                "gold_leads_per_stage",
                conn,
                if_exists="replace",
                index=False
            )

        # ========================================
        # Average Followup Days per Stage
        # ========================================

        if 'funnel_stage' in df.columns and 'followup_days' in df.columns:
            df['followup_days'] = pd.to_numeric(df['followup_days'], errors='coerce')

            avg_followup_days = (
                df.groupby('funnel_stage')['followup_days']
                .mean()
                .reset_index(name='avg_followup_days')
            )

            avg_followup_days.to_sql(
                "gold_avg_followup_days",
                conn,
                if_exists="replace",
                index=False
            )

        conn.commit()
        conn.close()

        print("\n Gold layer processed successfully.", flush=True)

    except Exception as e:
        print(" Error in Gold Layer:", e)
        conn.close()


if __name__ == "__main__":
    load_gold()