from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from powerBi_Automation.utils.logger import get_logger
from powerBi_Automation.utils.yaml_loader import load_yaml

logger = get_logger("browser")


def get_chrome_driver(CHROME_CONFIG_PATH):
    logger.info("loading Chrom Config...")
    chrome_cfg = load_yaml(CHROME_CONFIG_PATH)
    chrome_options = Options()

    #Add chrome Arguments
    for arg in chrome_cfg.get("chrome_options",{}).get("arguments",[]):
        chrome_options.add_argument(arg)

    # Add Preferences
    prefs = chrome_cfg.get("chrome_options",{}).get("prefs",{})
    if prefs:
        chrome_options.add_experimental_option("prefs",prefs)

    logger.info("Launching Chrome WebDriver...")
    driver = webdriver.Chrome(options=chrome_options)
    return driver
