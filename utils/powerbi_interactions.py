
from datetime import datetime
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def wait_overlay_clear(driver, timeout=10):
    """Wait until Angular CDK backdrop disappears."""
    try:
        WebDriverWait(driver, timeout).until_not(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, "div.cdk-overlay-backdrop.cdk-overlay-backdrop-showing")
            )
        )
    except Exception:
        pass



def close_overlay_if_any(driver):
    try:
        overlay = driver.find_element(By.CSS_SELECTOR, ".cdk-overlay-backdrop")
        ActionChains(driver).send_keys(Keys.ESCAPE).perform()
        WebDriverWait(driver, 2).until(
            EC.invisibility_of_element_located((By.CSS_SELECTOR, ".cdk-overlay-backdrop"))
        )
        print("Overlay closed via ESC.")
    except:
        pass



def safe_click(driver, element):
    """
    Click with fallback: normal click -> JS click -> close overlay -> JS click again.
    Returns True if click succeeded, else False.
    """
    try:
        element.click()
    except:
        driver.execute_script("arguments[0].click();", element)



def find_input_by_aria(driver, label_prefix):
    """Find date input by aria-label prefix: 'Start date' or 'End date'."""
    xpath = f"//input[contains(@class,'date-slicer-datepicker') and starts-with(@aria-label, '{label_prefix}')]"
    return WebDriverWait(driver, 20).until(EC.visibility_of_element_located((By.XPATH, xpath)))


def commit_date(driver, input_element):
    input_element.send_keys(Keys.ENTER)
    input_element.send_keys(Keys.TAB)
    driver.execute_script("arguments[0].dispatchEvent(new Event('change'));", input_element)


def to_m_d_yyyy_str(date_str: str) -> str:
    """
    Normalize string to M/d/yyyy (no leading zeros), as expected by Power BI slicer.
    Example: '12/01/2025' -> '12/1/2025'
    """
    try:
        dt = datetime.strptime(date_str.strip(), "%m/%d/%Y")
        return f"{dt.month}/{dt.day}/{dt.year}"
    except Exception:
        # If input already in desired form or parsing fails, return as-is
        return date_str



def parse_m_d_yyyy(s: str) -> datetime:
    return datetime.strptime(s.strip(), "%m/%d/%Y")



def extract_range_from_aria(aria_label: str):
    """
    Parse 'Available input range X to Y' from aria-label.
    Returns (min_str, max_str) or (None, None) if absent.
    Example aria:
      'Start date. Available input range 6/1/2025 to 12/1/2025'
    """
    if not aria_label or "Available input range" not in aria_label:
        return None, None
    rng = aria_label.split("Available input range", 1)[1].strip()
    try:
        min_s, max_s = [p.strip() for p in rng.split("to")]
        return min_s, max_s
    except Exception:
        return None, None



def clamp_date_str(date_str: str, min_s: str | None, max_s: str | None) -> str:
    """
    Clamp target date string to [min_s, max_s] if provided.
    Returns a string in M/d/yyyy format.
    """
    try:
        dt = parse_m_d_yyyy(to_m_d_yyyy_str(date_str))
    except Exception:
        # Fall back to normalized string
        return to_m_d_yyyy_str(date_str)

    if min_s:
        dmin = parse_m_d_yyyy(min_s)
        if dt < dmin:
            dt = dmin
    if max_s:
        dmax = parse_m_d_yyyy(max_s)
        if dt > dmax:
            dt = dmax
    return f"{dt.month}/{dt.day}/{dt.year}"





