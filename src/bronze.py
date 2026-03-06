# src/bronze.py

import os
import sys
import logging
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from google.auth.exceptions import TransportError
from requests.exceptions import ConnectionError
from database import get_connection


# -------------------- Logging Setup --------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def get_credentials_path():
    """
    Tries multiple locations to find service_account.json
    """

    # 1️ Check Environment Variable (Best Practice)
    env_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if env_path and os.path.exists(env_path):
        return env_path

    # 2️ Check inside src folder
    base_dir = os.path.dirname(os.path.abspath(__file__))
    src_path = os.path.join(base_dir, "service_account.json")
    if os.path.exists(src_path):
        return src_path

    # 3️ Check project root (one level above src)
    root_path = os.path.join(base_dir, "../service_account.json")
    if os.path.exists(root_path):
        return root_path

    return None


def load_bronze():
    try:
        logging.info("Starting Bronze Layer Load...")

        # -------------------- Find Credentials --------------------
        cred_path = get_credentials_path()

        if not cred_path:
            raise FileNotFoundError(
                "service_account.json not found.\n"
                "Place it inside src/, project root, or set GOOGLE_APPLICATION_CREDENTIALS."
            )

        logging.info(f"Using credentials from: {cred_path}")

        # -------------------- Google API Scope --------------------
        scope = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]

        creds = Credentials.from_service_account_file(
            cred_path,
            scopes=scope
        )

        client = gspread.authorize(creds)

        # -------------------- Open Google Sheet --------------------
        sheet = client.open_by_url(
            "https://docs.google.com/spreadsheets/d/12KhEkErRvoR7TvYev9yICqim3w-O_zRZGuop-K5FleU/edit"
        ).sheet1

        logging.info("Connected to Google Sheet successfully.")

        # -------------------- Fetch Data --------------------
        data = sheet.get_all_records()
        df = pd.DataFrame(data)

        if df.empty:
            logging.warning("Google Sheet is empty.")
            return

        logging.info(f"Fetched {len(df)} rows from Google Sheets.")

        # -------------------- Save to SQLite --------------------
        conn = get_connection()

        df.to_sql(
            "bronze_crm_leads",
            conn,
            if_exists="replace",
            index=False
        )

        conn.commit()
        conn.close()

        logging.info("Bronze layer loaded successfully.")

    except TransportError:
        logging.error("Network error: Cannot connect to Google APIs. Check internet/DNS.")
        sys.exit(1)

    except ConnectionError:
        logging.error("Connection failed. Check internet connection.")
        sys.exit(1)

    except Exception as e:
        logging.error(f"Unexpected error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    load_bronze()