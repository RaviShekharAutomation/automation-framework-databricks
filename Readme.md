
# PowerBI Automation – Unify (Digital, AOCS, IFS)

Automates extraction of **card/tile values** from Power BI dashboards for **Digital, AOCS, and IFS** domains, applies per-page **date slicers**, and consolidates results into a **single DataFrame** exported to Excel/CSV.

> Built with Python + Selenium. Supports **two navigation routes**:
> 1) **Direct-URL** (recommended): open domain-specific report via `report_id`.
> 2) **UI route**: click **NPS Performance** → select **Digital/AOCS/IFS** → re-apply date.

---

## ⚙️ Project Structure
```
powerBi_Automation/
├─ main.py
├─ services/
│  └─ powerbi_services.py            # navigation + date slicer + extraction + DF save
├─ extractors/
│  └─ powerbi_cards.py               # reads card/tile name & value
├─ drivers/
│  └─ browser.py                     # Chrome driver bootstrap
├─ utils/
│  ├─ selenium_utils.py              # wait_clickable, wait_for_sec
│  ├─ yaml_loader.py                 # load_yaml
│  └─ logger.py                      # get_logger
├─ config/
│  ├─ run_config.yml                 # services + route selection
│  ├─ chrome_config.yml              # Chrome profile/options
│  └─ powerBi_config.yml             # URL template, report_ids, xpaths
└─ output/
   └─ unify_nps_cards.xlsx           # combined DF output
```

---

## 📦 Requirements
Install dependencies:
```bash
pip install -r requirements.txt
```
Key packages:
- `selenium` for browser automation
- `webdriver-manager` for ChromeDriver
- `pandas` for DataFrame + Excel export
- `PyYAML` for config files
- `openpyxl`, `xlrd` for Excel I/O

> **Note:** If you use a fixed ChromeDriver binary/version, you can remove `webdriver-manager`.

---

## 🔑 Configuration

### `config/powerBi_config.yml`
Use **URL template** with domain-wise `report_id` and common query parameters.

```yaml
powerbi:
  dashboards:
    unify:
      url_template: "https://app.powerbi.com/groups/256a7517-3b72-4c07-8878-2a09c6571491/reports/{report_id}/ReportSectionde0bc3fa2887f4fceeb0?ctid=73f2e714-a32e-4697-9449-dffe1df8a5d5&experience=power-bi&clientSideAuth=0"

      report_ids:
        Digital: "8abb8671-812c-487a-b736-a7aec5d9c36c"
        AOCS:    "cca9afff-8b2e-463c-ba57-5582d319fa2b"
        IFS:     "49de90c4-8800-4eb0-ac2e-e7ca5623e88f"   # example

      xpaths:
        start_calendar_xpath: "(//div[@aria-label='Response Date ']//div[@class='date-slicer-control date-slicer-datepicker-wrapper']//button)[1]"
        end_calendar_xpath:   "(//div[@aria-label='Response Date ']//div[@class='date-slicer-control date-slicer-datepicker-wrapper']//button)[2]"
        input_box_xpath_start_date: "(//input[contains(@class,'date-slicer-datepicker')])[1]"
        input_box_xpath_end_date:   "(//input[contains(@class,'date-slicer-datepicker')])[2]"

      ui:  # optional, only if you must navigate via button
        nps_button_xpath: "//button[normalize-space()='NPS Performance']"
        domain_option_xpath_template: "//span[normalize-space(text())='{{DOMAIN}}']"

  settings:
    date_offset_days: 4
```

> Ensure the URL uses `&` (not HTML-encoded `&amp;`). Power BI pages often load inside an **iframe**; selectors above are tuned for the Unify report.

### `config/run_config.yml`
Select service and route:
```yaml
services:
  - powerbi

powerBi:
  dashboard_name: "unify"
  route: "url"    # "url" for Direct-URL (recommended) or "ui" for NPS button route
```

### `config/chrome_config.yml`
Define Chrome options (example):
```yaml
chrome:
  headless: false
  user_data_dir: "C:/Users/YourUser/AppData/Local/Google/Chrome/User Data"  # keep SSO session
  disable_infobars: true
  incognito: false
```

---

## ▶️ Running the automation
From project root:
```bash
python powerBi_Automation/main.py
```
Output:
- `output/unify_nps_cards.xlsx` with columns: `Domain | Metric | Value | AsOfDate`

---

## 🧠 How it works (core flow)
1. **Navigation**
   - Route **URL**: build final URL from `url_template + report_id` and `driver.get(url)`
   - Route **UI**: go to base report, click **NPS Performance**, select domain
2. **Date slicer** per domain
   - Switch to report iframe if present
   - Open calendar buttons (if needed)
   - Pick inputs by `aria-label` (Start/End), not index
   - Parse each input’s **allowed range** from `aria-label` and **clamp** target
   - Type in `M/d/yyyy` (no leading zeros) and **commit** using `ENTER + TAB` (with JS events fallback)
3. **Extraction**
   - `extract_powerbi_tiles(driver)` reads each card’s **top** (name) and **bottom** (value)
4. **DataFrame build**
   - Append rows and export to **Excel** (or CSV if preferred)

---

## 🛠️ Troubleshooting

### ElementClickInterceptedException (Angular CDK overlay)
If a click is intercepted by `cdk-overlay-backdrop`:
- Send **ESC**, wait for overlay to disappear, then try click again or use **JS click**
- Prefer typing directly into inputs using `aria-label` selectors

### Date not applying on IFS (but works on Digital)
- Enforce **`M/d/yyyy`** format (e.g., `12/1/2025`)
- Clamp to input’s **available range** parsed from `aria-label`
- Use **ENTER + TAB** to commit; body click may be ignored inside iframe

### Blank/redirected page after `get(url)`
- Ensure Chrome is launched with a **logged-in profile** (`user_data_dir`) to keep SSO
- Wait for a stable element (date slicer) with explicit **WebDriverWait**

### Iframe issues
- Always **switch to report iframe** before interacting with slicers/cards
- After navigation, `driver.switch_to.default_content()` then re-detect iframe

### URLs
- Use raw `&` in URLs; avoid `&amp;`

---

## 🧪 Extending the project
- Save CSV alongside Excel:
  ```python
  df.to_csv("output/unify_nps_cards.csv", index=False)
  ```
- Add retries around flaky waits using `tenacity` (optional)
- Normalize metric names across domains if needed

---

## 📄 License
Internal automation for InterGlobe Aviation Limited (IndiGo). Use within authorized environments only.

---

## 🙋 Support
- Ping **Ravi Shekhar** / **Digital, ISC** team
- For code adjustments (locators/flows), update `config/*.yml` and `services/powerbi_services.py`

