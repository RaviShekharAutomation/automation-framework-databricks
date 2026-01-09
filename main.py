import os

import pandas as pd
from powerBi_Automation.validation.powerBi_validation import execute_validation
from services.powerbi_services import execute_powerbi_source,execute_powerbi_target
from services.ott_otp_powerbi_services import execute_ott_otp_services
# from powerBi_Automation.extractors.unifyCxDataExtraction import execute_unify_cx_target
from powerBi_Automation.executor.executor import execute_validation_ott_otp
from powerBi_Automation.email.email_reporter import send_validation_report
from utils.yaml_loader import load_yaml
from utils.logger import get_logger


#------------------Logger---------------------
logger = get_logger("MAIN")

#--------------------------------------
#   Chrome Driver Setup
#---------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_DIR = os.path.join(BASE_DIR,"config", "run_config.yml")
CHROME_CONFIG_PATH = os.path.join(BASE_DIR,"config","chrome_config.yml")
POWERBI_CONFIG = os.path.join(BASE_DIR,"config","powerBi_config.yml")
EMAIL_CONFIG = os.path.join(BASE_DIR,"config","email_config.yml")
def main():

    logger.info("Loading run configurations...")
    run_config = load_yaml(CONFIG_DIR)

    selected_services = run_config.get("services",[])
    logger.info(f"services selected for execution: {selected_services}")

    if not selected_services:
        logger.warning("No services selected.Existing")
        return

    for service in selected_services:

        logger.info(f"Starting service: {service}")

        if service.lower() == "powerbi":
            # route = run_config.get("powerBi", {}).get("route", "url")
            # source_df = execute_powerbi_source(run_config, POWERBI_CONFIG, CHROME_CONFIG_PATH, route=route)
            # target_df = execute_powerbi_target(run_config, POWERBI_CONFIG, CHROME_CONFIG_PATH, route=route)
            # # unifyCx_target = execute_unify_cx_target(run_config, POWERBI_CONFIG, CHROME_CONFIG_PATH, route=route)
            # # unifyCx_target_df = pd.DataFrame(unifyCx_target)
            # validation_df = execute_validation(source_df,target_df)
            # result = send_validation_report(EMAIL_CONFIG,validation_df)
            execute_validation_ott_otp(EMAIL_CONFIG,run_config, POWERBI_CONFIG, CHROME_CONFIG_PATH)
    logger.info("All Selected services executed successfully")

#----------------------------------------------------
# Start Script
#-----------------------------------------------------
if __name__ == "__main__":
    main()


