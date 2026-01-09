
from selenium.webdriver import Keys
from powerBi_Automation.utils.selenium_utils import wait_clickable,wait_for_sec
from powerBi_Automation.utils.powerbi_interactions import (
    wait_overlay_clear,
    close_overlay_if_any,
    safe_click,
    to_m_d_yyyy_str,
    extract_range_from_aria,
    clamp_date_str,
    commit_date,
)



def set_date_range(driver, xpaths, target_date):
    """
    Sets End date first, then Start date:
    - No iframe dependency (optional switch removed)
    - Normalize to M/d/yyyy
    - Use aria-label for input reliability
    - Clamp target date to allowed range
    - Handle Angular CDK overlay
    - Safe click fallback for calendar buttons
    - Commit via ENTER+TAB + JS events
    """

    # Normalize date format
    target_date_norm = to_m_d_yyyy_str(target_date)

    # -------------------
    # END DATE
    # -------------------
    close_overlay_if_any(driver)
    end_btn = wait_clickable(driver, xpaths["end_calendar_xpath"])
    safe_click(driver, end_btn)

    try:
        end_input = wait_clickable(driver, xpaths["input_box_xpath_end_date"])
        # end_input = find_input_by_aria(driver, "End date")
    except:
        end_input = wait_clickable(driver, xpaths["input_box_xpath_end_date"])

    end_aria = end_input.get_attribute("aria-label") or ""
    e_min, e_max = extract_range_from_aria(end_aria)
    end_value = clamp_date_str(target_date_norm, e_min, e_max)

    end_input.clear()
    end_input.send_keys(Keys.CONTROL, 'a')
    end_input.send_keys(Keys.BACKSPACE)
    end_input.send_keys(end_value)
    commit_date(driver, end_input)
    close_overlay_if_any(driver)

    # -------------------
    # START DATE
    # -------------------
    start_btn = wait_clickable(driver, xpaths["start_calendar_xpath"])
    safe_click(driver, start_btn)

    try:
        start_input = wait_clickable(driver, xpaths["input_box_xpath_start_date"])
        # start_input = find_input_by_aria(driver, "Start date")
    except:
        start_input = wait_clickable(driver, xpaths["input_box_xpath_start_date"])

    start_aria = start_input.get_attribute("aria-label") or ""
    s_min, s_max = extract_range_from_aria(start_aria)
    start_value = clamp_date_str(target_date_norm, s_min, s_max)

    start_input.clear()
    start_input.send_keys(Keys.CONTROL, 'a')
    start_input.send_keys(Keys.BACKSPACE)
    start_input.send_keys(start_value)
    commit_date(driver, start_input)
    close_overlay_if_any(driver)
