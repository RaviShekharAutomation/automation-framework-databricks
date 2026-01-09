"""
File: unifycx_data_value.py
Purpose:
    - Scroll PowerBI KPI cards
    - Click each KPI once
    - Extract Main KPI + Related KPI data
    - Return table-friendly structured data
"""

import time
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import StaleElementReferenceException
from powerBi_Automation.utils.selenium_utils import wait_for_sec,wait_for_element
from powerBi_Automation.drivers.browser import get_chrome_driver
from powerBi_Automation.utils.logger import get_logger
from powerBi_Automation.utils.yaml_loader import load_yaml

logger = get_logger("landed on UnifyCX App ")


def execute_unify_cx_target(config, power_config, chrome_config_path, route="url"):
    """
    Orchestrator function:
    - Handles scrolling
    - Handles KPI clicking
    - Calls KPI data extraction
    """

    # global driver
    logger.info("Executing PowerBI Services...")
    dashboard_name = config["powerBi"]["dashboard_name"][2]
    pbi_cfg = load_yaml(power_config)
    dashboard = pbi_cfg["powerbi"]["dashboards"][dashboard_name]
    url = dashboard["url"]
    settings = pbi_cfg["powerbi"]["settings"]
    xpaths = dashboard["xpaths"]


    extracted_kpis = []
    visited_kpis = set()
    if route == "url":
        # ✅ Direct URL using report_id (No KeyError now)
        if not url:
            raise ValueError("url_template missing in powerBi_config.yml")
        logger.info(f"Navigating via Direct URL: {url}")
        driver = get_chrome_driver(chrome_config_path)
        driver.get(url)
        wait_for_sec(15)


    actions = ActionChains(driver)
    # ------------------------------------------------
    # Activate graph once (required for correct KPI load)
    # ------------------------------------------------
    graph_elements = driver.find_elements(By.XPATH, xpaths["graph_rect_xpath"])
    if graph_elements:
        graph_elements[-1].click()

    # Locate scroll bar
    scroll_bar = driver.find_element(By.XPATH, xpaths["scroll_bar_xpath"])

    # ------------------------------------------------
    # Scroll + KPI click loop
    # ------------------------------------------------
    while True:
        found_new_kpi = False
        kpi_cards = driver.find_elements(By.XPATH, xpaths["kpi_card_xpath"])

        # Last card is usually blank → skip
        for card in kpi_cards[:-1]:
            kpi_name = card.text.strip()

            if kpi_name and kpi_name not in visited_kpis:
                card.click()
                fetch_kpi_data(driver, xpaths, settings, extracted_kpis)

                visited_kpis.add(kpi_name)
                found_new_kpi = True
                time.sleep(3)

        # Break loop when no new KPI is found
        if not found_new_kpi:
            break

        # Scroll horizontally
        actions.click_and_hold(scroll_bar) \
            .move_by_offset(settings["scroll_offset_px"], 0) \
            .release() \
            .perform()

    return extracted_kpis


def get_svg_values_via_js(driver):
    # JS se tspan texts nikaalo—no WebElement list = no stale
    script = """
      const nodes = document.querySelectorAll("svg.card[aria-label*='Compare'] tspan");
      return Array.from(nodes).map(n => (n.textContent || '').trim()).map(t => t.replace(/[K%]/g, '').trim()).filter(t => t.length);
    """
    return driver.execute_script(script)


def fetch_kpi_data(driver, xpaths, settings, kpi_table):
    """
    Extract:

    - Main KPI name & value
    - Related KPI names & values
    """

    # ------------------------------------------------
    # Helper: Safe text extraction (SVG + stale proof)
    # ------------------------------------------------
    def safe_get_text(element):
        try:
            wait_for_sec(1)
            text = element.text.strip()
            if text:
                return text
            # Fallback for SVG text
            return driver.execute_script(
                "return arguments[0].textContent.trim();", element
            )
        except StaleElementReferenceException:
            return ""

    # ------------------------------------------------
    # MAIN KPI EXTRACTION
    # ------------------------------------------------
    main_kpi_name = safe_get_text(
            wait_for_element(driver, xpaths["main_kpi_name_xpath"], 2)
    )


    main_kpi_value = safe_get_text(
        wait_for_element(driver, xpaths["main_kpi_value_xpath"],2)

    )
    wait_for_sec(2)
    kpi_table.append({
        "KPI_Type": "Main KPI",
        "KPI_Name": main_kpi_name,
        "KPI_Value": main_kpi_value
    })

    # ------------------------------------------------
    # RELATED KPI EXTRACTION
    # ------------------------------------------------
    related_name_elements = driver.find_elements(
        By.XPATH, xpaths["related_kpi_name_xpath"]
    )
    related_names = [
        safe_get_text(e) for e in related_name_elements if safe_get_text(e)
    ]

    # Fetch related KPI values using JS (stable for SVG)
    related_values = get_svg_values_via_js(driver)

    value_index_map = settings["related_kpi_name_order"]

    # Align KPI names with correct values
    for index, name in enumerate(related_names):
        mapped_index = value_index_map[index] if index < len(value_index_map) else index
        value = related_values[mapped_index] if mapped_index < len(related_values) else ""

        kpi_table.append({
            "KPI_Type": "Related KPI",
            "KPI_Name": name,
            "KPI_Value": value
        })
