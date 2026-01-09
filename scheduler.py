import schedule
import os
from powerBi_Automation.executor.executor import execute_validation_ott_otp
from powerBi_Automation.utils.yaml_loader import load_yaml
from powerBi_Automation.utils.selenium_utils import wait_for_sec
from powerBi_Automation.utils.logger import get_logger
from pathlib import Path


logger = get_logger("Scheduler started")

MAX_RUNS = 10
run_count = 0
is_running = False
# BASE_DIR = Path(__file__).resolve().parents[0]
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_DIR = os.path.join(BASE_DIR,"config", "run_config.yml")
CHROME_CONFIG_PATH = os.path.join(BASE_DIR,"config","chrome_config.yml")
POWERBI_CONFIG = os.path.join(BASE_DIR,"config","powerBi_config.yml")
EMAIL_CONFIG = os.path.join(BASE_DIR,"config","email_config.yml")
run_config = load_yaml(CONFIG_DIR)

import time

INTERVAL_SECONDS = 460  # 4 minutes
MAX_RUNS = 10


def job():
    print("Validation started...")
    execute_validation_ott_otp(EMAIL_CONFIG,run_config, POWERBI_CONFIG, CHROME_CONFIG_PATH)


if __name__ == "__main__":
    run_count = 0
    print("Scheduler started...")

    while run_count < MAX_RUNS:
        job()
        run_count += 1
        print(f"Completed run #{run_count}")
        wait_for_sec(INTERVAL_SECONDS)

    print("Max run limit reached. Scheduler stopped.")