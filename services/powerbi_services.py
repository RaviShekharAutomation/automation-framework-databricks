import os


import pandas as pd
from powerBi_Automation.utils.logger import get_logger
from powerBi_Automation.drivers.browser import get_chrome_driver
from powerBi_Automation.extractors.powerbi_cards import extract_powerbi_tiles
from powerBi_Automation.utils.powerbi_interactions import safe_click
from powerBi_Automation.utils.selenium_utils import wait_clickable,wait_for_sec
from powerBi_Automation.utils.yaml_loader import load_yaml
from datetime import datetime, timedelta
from powerBi_Automation.services.powerbi_datefilter import set_date_range
from selenium.webdriver.common.by import By
logger = get_logger("POWERBI")



def build_url(url_template: str, report_id: str) -> str:
    return url_template.format(report_id=report_id)


def navigate_via_url(driver, url):
    logger.info(f"Navigating via Direct URL: {url}")
    driver.get(url)
    wait_for_sec(8)  # report load settle


def navigate_via_ui(driver, base_url, ui_cfg, domain):
    logger.info(f"Navigating via UI to domain: {domain}")
    driver.get(base_url)
    wait_for_sec(6)

    # Click NPS Performance
    nps_btn = wait_clickable(driver, ui_cfg["nps_button_xpath"])
    nps_btn.click()
    wait_for_sec(3)

    # Select domain from list
    option_xpath = ui_cfg["domain_option_xpath_template"].replace("{{DOMAIN}}", domain)
    domain_opt = wait_clickable(driver, option_xpath)
    domain_opt.click()
    wait_for_sec(6)  # page transition


def execute_powerbi_source(config, power_config, chrome_config_path, route="url"):
    """
    route: "url" or "ui"
    """
    logger.info("Executing PowerBI Services...")
    dashboard_name = config["powerBi"]["dashboard_name"][0]
    pbi_cfg = load_yaml(power_config)

    dashboard = pbi_cfg["powerbi"]["dashboards"][dashboard_name]
    settings  = pbi_cfg["powerbi"]["settings"]
    xpaths    = dashboard["xpaths"]
    url_tmpl = dashboard.get("url_template")
    report_ids = dashboard.get("report_ids", {})

    routes    = dashboard.get("routes", {})
    ui_cfg    = dashboard.get("ui", {})

    DAY_OFFSET  = settings["date_offset_days"]
    target_date = (datetime.now() - timedelta(days=DAY_OFFSET)).strftime("%m/%d/%Y")

    domains = ["Digital", "IFS","AOCS"]


    rows = []

    for domain in domains:
        logger.info(f"--- Domain: {domain} ---")
        if route == "url":
            # ✅ Direct URL using report_id (No KeyError now)
            if not url_tmpl:
                raise ValueError("url_template missing in powerBi_config.yml")
            rid = report_ids.get(domain)
            if not rid:
                raise ValueError(f"report_id missing for domain: {domain}")
            url = build_url(url_tmpl, rid)
            logger.info(f"Navigating via Direct URL: {url}")
            driver = get_chrome_driver(chrome_config_path)
            driver.get(url)
            wait_for_sec(8)

        else:
            # UI route (NPS Performance -> select domain)
            base_url = routes.get("Digital", {}).get("url") or dashboard.get("url")
            if not base_url:
                raise ValueError("Base URL missing for UI navigation.")
            navigate_via_ui(driver, base_url, ui_cfg, domain)

        #Before applying the datefilter Clearing all filters
        logger.info("clearing all filters")
        wait_for_sec(5)
        clear_filter = wait_clickable(driver, xpaths["clear_filter"])
        safe_click(driver,clear_filter)

        # Re-apply date slicers after navigation
        logger.info("Appplying Response Date filter ")
        set_date_range(driver, xpaths, target_date)

        # Extract tile values
        tiles = extract_powerbi_tiles(driver) or {}
        for metric, value in tiles.items():
            rows.append({
                "Domain": domain,
                "Metric": metric,
                "Value": value,
                "AsOfDate": target_date
            })

    df = pd.DataFrame(rows)
    out_dir  = "output"
    out_file = os.path.join(out_dir, "unify_nps_cards.xlsx")
    os.makedirs(out_dir, exist_ok=True)
    df.to_excel(out_file, index=False)
    logger.info(f"Saved combined DataFrame: {out_file}")
    return df



# powerBi_services.py


# ... (rest of your existing imports)

def execute_powerbi_target(config, power_config, chrome_config_path, route="url"):
    """
    Target executor for UnifyCX using the existing framework.
    - Returns a pandas DataFrame of extracted KPI rows.
    - Optional 'save' flag: if True, also writes the DataFrame to Excel.
    - No changes to existing source code paths.

    Args:
        config               : run_config.yml contents (dict)
        power_config         : path to powerBi_config.yml
        chrome_config_path   : path to chrome_config.yml
        route                : "url" (default) or "ui"
        save                 : bool (default False) -> whether to save xlsx

    Returns:
        pd.DataFrame : rows with columns [Domain, Metric, Value, AsOfDate]
    """
    """
       route: "url" or "ui"
       """
    logger.info("Executing PowerBI Services...")
    dashboard_name = config["powerBi"]["dashboard_name"][1]
    pbi_cfg = load_yaml(power_config)
    dashboard = pbi_cfg["powerbi"]["dashboards"][dashboard_name]
    url = dashboard["url"]
    settings = pbi_cfg["powerbi"]["settings"]
    kpi_list = settings["kpi_list"]
    xpaths = dashboard["xpaths"]
    pagination = settings["nav_index_map"]
    routes = dashboard.get("routes", {})
    ui_cfg = dashboard.get("ui", {})

    DAY_OFFSET = settings["date_offset_days"]
    target_date = (datetime.now() - timedelta(days=DAY_OFFSET)).strftime("%m/%d/%Y")
    if route == "url":
        # ✅ Direct URL using report_id (No KeyError now)
        if not url:
            raise ValueError("url_template missing in powerBi_config.yml")
        logger.info(f"Navigating via Direct URL: {url}")
        driver = get_chrome_driver(chrome_config_path)
        driver.get(url)
        wait_for_sec(15)


    logger.info("Executing PowerBI Target...")
    rows = []
    for kpi in kpi_list:
        xpath_card = xpaths["xpath_card"].format(kpi=kpi)
        page_navigation_xpath = xpaths["page_navigation_xpath"]

        try:
            # --- Page Navigation logic (ADDED) ---
            page_navigations = driver.find_elements(By.XPATH, page_navigation_xpath)

            # Map KPI to which page navigation tile to click (0-based indices)
            nav_index_map = settings.get("nav_index_map", {})

            if kpi in nav_index_map:
                idx = nav_index_map[kpi]
                if 0 <= idx < len(page_navigations):
                    try:
                        # Scroll into view (optional) and click
                        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", page_navigations[idx])
                        wait_for_sec(2)
                        print(f"Moving to next page: {kpi} page")
                        page_navigations[idx].click()
                        wait_for_sec(2)  # small pause in case navigation updates the page
                    except Exception as click_err:
                        # Soft-fail: continue even if click fails
                        print(f"Page navigation click failed for KPI '{kpi}' at index {idx}: {click_err}")
                else:
                    print(
                        f"Page navigation index {idx} out of range for KPI '{kpi}'. Found {len(page_navigations)} tiles.")
            # --- End of Page Navigation logic ---

            # Your card/value extraction — unchanged
            cards = driver.find_elements(By.XPATH, xpath_card)
            for card in cards:
                name = card.get_attribute("innerHTML")
                if any(word in name for word in ["Snacks", "Email"]):
                    name = name.split(" ")[0]

                value_xpath = f"//visual-container//div[contains(@aria-label,'{name}')]//p//following-sibling::p/..//visual-modern//div//*[local-name()='svg']//*[local-name()='tspan']"
                value = driver.find_element(By.XPATH, value_xpath).get_attribute("innerHTML")
                rows.append({
                    "KPI_Name": name,
                    "KPI_Value": value
                })
                logger.info(f"{name} => {value}")

        except Exception as e:
            value = None  # value not found (kept as-is)
    df = pd.DataFrame(rows)
    return df












