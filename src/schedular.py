import schedule
import time
import logging
from pathlib import Path
import sys
import os

# -------------------- Fix Import Path --------------------
BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
sys.path.append(str(BASE_DIR))

from etl import run_pipeline   # importing your latest ETL function

# -------------------- Setup Logging --------------------
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    filename=LOG_DIR / "etl.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

# -------------------- Wrapper to Run ETL --------------------
def run_pipeline_with_logging():
    logging.info("Scheduled ETL run started")
    print("Scheduled ETL run started...")

    try:
        run_pipeline()
        logging.info("Scheduled ETL run completed successfully")
        print("Scheduled ETL run completed successfully")

    except Exception as e:
        logging.error(f"Scheduled ETL run failed: {e}")
        print(f"Scheduled ETL run failed: {e}")

# -------------------- Run Immediately --------------------
run_pipeline_with_logging()

# -------------------- Schedule Daily at 11:00 AM --------------------
schedule.every().day.at("11:00").do(run_pipeline_with_logging)

print("ETL automation started. Waiting for scheduled runs at 11:00 AM...")

# -------------------- Keep Script Running --------------------
while True:
    schedule.run_pending()
    time.sleep(60)   # check every minute