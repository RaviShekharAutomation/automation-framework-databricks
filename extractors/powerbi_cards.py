
from selenium.webdriver.common.by import By
from powerBi_Automation.utils.logger import get_logger
from powerBi_Automation.utils.selenium_utils import wait_for_element

logger = get_logger("Extracting Cards Values")
# --------------------------------------------------------
#   Extract PowerBI Red Tile Values
# --------------------------------------------------------

def extract_powerbi_tiles(driver):
    logger.info("Extracting Power BI red tile values...")

    try:
        cards = driver.find_elements(By.XPATH, "//div[contains(@class,'contentTextContainer')]")
        if not cards:
            logger.warning("No Power BI card tiles found.")
            return

        results = {}
        #".//p[contains(@class,'top')]"

        for card in cards:

            name = card.find_element(By.XPATH, ".//*[(self::p or self::h4) and contains(@class,'top')]").text
            try:
                value = card.find_element(By.XPATH, ".//p[contains(@class,'bottom')]").text
            except:
                value = "N/A"
            logger.info(f"{name} => {value}")
            results[name] = value
        return results

    except Exception as e:
        logger.error(f"Error extracting tile values: {e}")
        return {}
