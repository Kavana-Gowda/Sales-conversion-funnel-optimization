# src/etl.py

from bronze import load_bronze
from silver import load_silver
from gold import load_gold
import logging
import os
from contextlib import redirect_stdout
from io import StringIO
import webbrowser
import sys

# -------------------- DASHBOARD URL ----   q1`1    q               ----------------
DASHBOARD_URL = "https://lookerstudio.google.com/reporting/d58c1c24-ab58-4c86-ad50-f506c9709edd/page/R1YqF"

# -------------------- PATH SETUP --------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(BASE_DIR, "../logs")
os.makedirs(LOG_DIR, exist_ok=True)

LOG_PATH = os.path.join(LOG_DIR, "etl.log")

# -------------------- LOGGING CONFIG --------------------
logging.basicConfig(
    filename=LOG_PATH,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

# -------------------- HELPER FUNCTION --------------------
def run_with_logging(func, layer_name):
    """
    Runs each ETL layer and captures print statements into logs.
    Stops pipeline if any layer fails.
    """
    buffer = StringIO()

    try:
        with redirect_stdout(buffer):
            func()

    except Exception as e:
        logging.error(f"{layer_name} layer failed: {e}")
        print(f" {layer_name} layer failed. Check logs.")
        sys.exit(1)

    output = buffer.getvalue()

    if output:
        for line in output.strip().split("\n"):
            logging.info(f"{layer_name}: {line}")
            print(f"{layer_name}: {line}")

    logging.info(f"{layer_name} layer completed successfully")
    print(f" {layer_name} layer completed successfully\n")


# -------------------- MAIN PIPELINE --------------------
def run_pipeline():
    logging.info("Pipeline started")
    print("\n Pipeline Started\n")

    run_with_logging(load_bronze, "Bronze")
    run_with_logging(load_silver, "Silver")
    run_with_logging(load_gold, "Gold")

    logging.info("Pipeline finished successfully")
    print(" Pipeline Finished Successfully\n")

    # Open Looker Studio dashboard only after success
    print(" Opening Dashboard...")
    webbrowser.open(DASHBOARD_URL)

# -------------------- ENTRY POINT --------------------
if __name__ == "__main__":
    run_pipeline()