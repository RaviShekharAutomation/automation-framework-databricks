from selenium.webdriver.common.by import By
from powerBi_Automation.utils.selenium_utils import wait_for_sec

def extract_metrics(driver,xpaths):
    names = driver.find_elements(By.XPATH, xpaths["XPATH_METRICS_NAMES"])
    values = driver.find_elements(By.XPATH, xpaths["XPATH_METRICS_VALUES"])

    metrics = {}
    for name, value in zip(names, values):
        metrics[name.text.strip()] = value.text.strip()

    return metrics

def select_day(driver, xpaths, day="today"):
    if day.lower() == "today":
        driver.find_element(By.XPATH, xpaths["XPATH_TODAY_BTN"]).click()
    elif day.lower() == "yesterday":
        driver.find_element(By.XPATH, xpaths["XPATH_YESTERDAY_BTN"]).click()
    wait_for_sec(3)