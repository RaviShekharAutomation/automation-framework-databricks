import pandas as pd
from datetime import datetime
import os

LOG_FILE = "output/execution_log.xlsx"


def log_execution(today_status, yesterday_status):
    logging_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    overall_status = (
        "PASS" if today_status == "PASS" and yesterday_status == "PASS"
        else "FAIL"
    )

    new_row = {
        "logging_time": logging_time,
        "today_status": today_status,
        "yesterday_status": yesterday_status,
        "overall_status": overall_status
    }

    if os.path.exists(LOG_FILE):
        df = pd.read_excel(LOG_FILE)
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    else:
        df = pd.DataFrame([new_row])

    df.to_excel(LOG_FILE, index=False)

    return LOG_FILE
