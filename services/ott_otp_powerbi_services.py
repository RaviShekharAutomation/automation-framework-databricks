
# -*- coding: utf-8 -*-
"""
Optimized PowerBI validation script for OTT-OTP dashboard.
- Reusable helper to navigate & extract metrics
- Robust error handling and logging
- Cleaned function signatures & fixed typos
- Comments added for clarity (Hinglish vibes)
"""

from datetime import datetime
import time
from typing import Dict, Any, Tuple

from powerBi_Automation.drivers.browser import get_chrome_driver
from powerBi_Automation.utils.date_utils import get_timestamp
from powerBi_Automation.utils.selenium_utils import wait_for_sec  # assuming explicit waits exist too
from powerBi_Automation.utils.yaml_loader import load_yaml
from powerBi_Automation.utils.logger import get_logger
from powerBi_Automation.extractors.ott_otp_data_extract import select_day, extract_metrics
from powerBi_Automation.validation.ott_otp_compare_metrics import compare_metrics
from powerBi_Automation.utils.email_template_ott_otp import build_html_template

logger = get_logger("ott_otp_powerBiDashboard")


def execute_ott_otp_services(
    config: Dict[str, Any],
    power_config: str,
    chrome_config_path: str,
) -> Tuple[str, str, str, str]:
    """
    Entry point to execute PowerBI validations for OTT-OTP dashboard for 'today' and 'yesterday'.
    - Loads dashboard YAML
    - Runs validation for both days
    - Returns HTML reports and statuses

    Args:
        config: Root config dict (expects config["powerBi"]["dashboard_name"] list).
        power_config: Path to YAML config for powerbi dashboards.
        chrome_config_path: Path to Chrome driver config JSON/YAML (as expected by get_chrome_driver).

    Returns:
        (today_html, yesterday_html, today_status, yesterday_status)
    """
    logger.info("Executing PowerBI Services for OTT-OTP...")

    # Defensive checks (avoid key errors)
    try:
        dashboard_name = config["powerBi"]["dashboard_name"][3]
    except (KeyError, IndexError):
        raise KeyError("config['powerBi']['dashboard_name'][2] not found. Please verify your config.")

    pbi_cfg = load_yaml(power_config)
    try:
        dashboard = pbi_cfg["powerbi"]["dashboards"][dashboard_name]
        url_source = dashboard["url_source"]
        url_target = dashboard["url_target"]
        xpaths = dashboard["xpaths"]
        # ui_cfg = dashboard.get("ui", {})  # reserved for future usage
    except KeyError as e:
        raise KeyError(f"Missing dashboard configuration key: {e}. Check YAML: {power_config}")

    # Run validations for both days
    today_html, today_status = validate_powerbi(
        day="today",
        url_s=url_source,
        url_t=url_target,
        xpaths=xpaths,
        chrome_config_path=chrome_config_path,
        build_html_template=build_html_template,
    )

    yesterday_html, yesterday_status = validate_powerbi(
        day="yesterday",
        url_s=url_source,
        url_t=url_target,
        xpaths=xpaths,
        chrome_config_path=chrome_config_path,
        build_html_template=build_html_template,
    )

    return today_html, yesterday_html, today_status, yesterday_status


def _navigate_and_extract(
    driver,
    url: str,
    day: str,
    xpaths: Dict[str, Any],

) -> Dict[str, Any]:
    """
    Helper: Goes to URL, selects the requested day, then extracts metrics.
    - Keeps waits minimal; relies on your page-specific utility functions.

    Args:
        driver: Selenium WebDriver instance.
        url: Target PowerBI URL (source/target).
        day: 'today' or 'yesterday'.
        xpaths: XPath config dict for extractors.
        wait_for_sec: Short sleep to stabilize load (if the page is heavy).

    Returns:
        Dict of extracted metrics.
    """
    logger.info(f"Navigating to: {url}")
    driver.get(url)

    # Short deterministic wait (use the smallest value that works reliably for your env)
    wait_for_sec(20)

    # Select the day filter (your custom selector)
    logger.info(f"Selecting day: {day}")
    select_day(driver, xpaths, day )

    # Extract metrics using xpaths config
    logger.info("Extracting metrics...")
    metrics = extract_metrics(driver, xpaths)
    logger.info(f"Extracted {len(metrics) if hasattr(metrics, '__len__') else 'N/A'} metrics.")
    return metrics


def validate_powerbi(
    day: str,
    url_s: str,
    url_t: str,
    xpaths: Dict[str, Any],
    chrome_config_path: str,
    build_html_template,
) -> Tuple[str, str]:
    """
    Validates metrics between SOURCE and TARGET PowerBI dashboards for a given day.
    - Builds HTML report using your email template builder.
    - Returns (html_report, overall_status).

    Args:
        day: 'today' or 'yesterday' (lowercase).
        url_s: Source dashboard URL.
        url_t: Target dashboard URL.
        xpaths: XPath config dict.
        chrome_config_path: Chrome driver config path.
        build_html_template: Function to build HTML report (imported).

    Returns:
        (html_report: str, overall_status: str ["PASS"/"FAIL"])
    """
    # Basic sanity (avoid accidental wrong input)
    if day.lower() not in {"today", "yesterday"}:
        raise ValueError(f"Unsupported day: {day}. Use 'today' or 'yesterday'.")

    t0 = time.perf_counter()
    timestamp = get_timestamp()
    report_date = datetime.now().strftime("%d-%m-%Y")

    driver = get_chrome_driver(chrome_config_path)
    logger.info(f"Chrome driver initialized with config: {chrome_config_path}")

    try:
        # SOURCE
        source_metrics = _navigate_and_extract(driver, url_s, day, xpaths)

        # TARGET
        target_metrics = _navigate_and_extract(driver, url_t, day, xpaths)

        # Compare
        logger.info("Comparing SOURCE vs TARGET metrics...")
        results, pass_count, fail_count, overall_status = compare_metrics(source_metrics, target_metrics)
        logger.info(f"Comparison done: PASS={pass_count}, FAIL={fail_count}, STATUS={overall_status}")

        # sections = [
        #     {
        #         "title": "Today",
        #         "results": overall_status
        #     },
        #     {
        #         "title": "Yesterday",
        #         "results": overall_status
        #     }
        # ]

        # Build HTML (use your template builder; adjust params if your function signature differs)
        html_report = build_html_template(
            report_title=f"OTT-OTP PowerBI Validation — {day.capitalize()}",
            runtimestamp=timestamp,
            results=results,
            pass_count=pass_count,
            fail_count=fail_count,
        )

        return html_report, overall_status

    except Exception as ex:
        # Robust error capture + fallback HTML
        logger.exception(f"Validation failed for day={day}: {ex}")

        error_results = [{
            "metric": "N/A",
            "source": None,
            "target": None,
            "status": "ERROR",
            "message": str(ex),
        }]

        # Minimal failure template (ensure your builder accepts these fields)

        html_report = build_html_template(
            report_title=f"OTT-OTP PowerBI Validation — {day.capitalize()} (FAILED)",
            runtimestamp=timestamp,
            results=error_results,
            pass_count=0,
            fail_count=1,
        )

        return html_report, "FAIL"

    finally:
        # Always close the driver to avoid zombie Chrome instances
        try:
            driver.quit()
            logger.info("Chrome driver closed.")
        except Exception:
            logger.warning("Failed to close Chrome driver cleanly.")
        elapsed = time.perf_counter() - t0
        logger.info(f"validate_powerbi({day}) completed in {elapsed:.2f}s.")

