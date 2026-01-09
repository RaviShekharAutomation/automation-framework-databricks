from nbclient.client import timestamp

from powerBi_Automation.utils.email_utils import send_email
from powerBi_Automation.utils.email_templates import build_email_template
from powerBi_Automation.utils.yaml_loader import load_yaml
from powerBi_Automation.utils.logger import get_logger
from datetime import datetime

logger = get_logger("Reporting through the email")


# def send_validation_report(email_config, validation_df):
#     try:
#         logger.info("loading recipeient list ")
#
#         email_cfg = load_yaml(email_config)
#         recipeient_list = email_cfg["recipients"]
#
#         """
#         This function checks PASS/FAIL status,
#         prepares the email template, attaches Excel,
#         and sends the report to the correct recipients.
#         """
#
#         logger.info("Selecting Recipient to whom to send the report")
#
#         # Decide recipients based on validation result
#         if (validation_df["Status"] == "FAIL").any():
#             status_summary = "❌ FAIL – Discrepancies Found"
#             recipients = recipeient_list["fail"]
#         else:
#             status_summary = "✅ PASS – All KPIs Matched"
#             recipients = recipeient_list["pass"]
#         # Build email HTML body
#         body = build_email_template(status_summary, validation_df)
#         timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#
#         # Save final output as attachment
#         file_path = "output//Unified_Validation_Report.xlsx"
#         validation_df.to_excel(file_path, index=False)
#         # Send email
#         send_email(
#             email_cfg,
#             subject="Unified Dashboard Validation Report",
#             body=body,
#             to=recipients,
#             attachments=[file_path],
#
#         )
#         logger.info("Email sent successfully")
#         return "Email sent successfully"
#     except Exception as e:
#         logger.error(f"Error while sending report:{e}",exc_info=True)
#         return f"Error occured: {str(e)}"




from datetime import datetime
import html  # for unescaping HTML entities (&lt; &gt; etc.)
from powerBi_Automation.utils.email_utils import send_email
from powerBi_Automation.utils.email_templates import build_email_template
from powerBi_Automation.utils.yaml_loader import load_yaml
from powerBi_Automation.utils.logger import get_logger
import os

logger = get_logger("Reporting through the email")

def send_validation_report(
    email_config,
    validation_df=None,
    *,
    # New optional args for HTML-mode:
    today_html=None,
    yesterday_html=None,
    today_status=None,
    yesterday_status=None,
    attachments=None  # optional list of file paths for HTML mode
):
    """
    Sends validation report via email.

    Two modes:
    1) DataFrame mode (backward-compatible):
       - Provide `validation_df`
       - Builds a PASS/FAIL summary HTML using `build_email_template`
       - Saves DF to Excel and attaches it

    2) HTML mode (preferred for detailed report):
       - Provide `today_html`, `yesterday_html`, `today_status`, `yesterday_status`
       - Sends combined HTML body (no Excel attachment by default unless provided in `attachments`)
    """
    try:
        logger.info("Loading recipient list...")
        email_cfg = load_yaml(email_config)
        recipient_list = email_cfg["recipients"]

        # ----------------------------
        # Mode 2: HTML (detailed report)
        # ----------------------------
        if today_html is not None or yesterday_html is not None:
            logger.info("Preparing HTML-mode email body...")

            # Sanity defaults
            today_html = today_html or ""
            yesterday_html = yesterday_html or ""
            today_status = (today_status or "PASS").upper()
            yesterday_status = (yesterday_status or "PASS").upper()

            # Choose recipients: any FAIL => fail group
            any_fail = (today_status == "FAIL") or (yesterday_status == "FAIL")
            recipients = recipient_list["fail"] if any_fail else recipient_list["pass"]

            # Unescape HTML entities so email renders correctly
            body_html = f"""
            <div style="font-family:Segoe UI,Arial,sans-serif;">
                {html.unescape(today_html)}
                <hr style="margin:24px 0;border:none;border-top:1px solid #ddd;">
                {html.unescape(yesterday_html)}
            </div>
            """

            subject = f"OTT-OTP Validation Report — Today: {today_status}, Yesterday: {yesterday_status}"

            send_email(
                email_cfg,
                subject=subject,
                body=body_html,
                to=recipients,
                attachments=(attachments or []),
            )
            logger.info("HTML report email sent successfully (detailed).")
            return "Email sent successfully (HTML mode)"

        # -----------------------------------
        # Mode 1: DataFrame (legacy/summary)
        # -----------------------------------
        if validation_df is None:
            raise ValueError("Either provide HTML inputs (today_html/yesterday_html...) or a validation_df.")

        logger.info("Selecting recipients based on DataFrame PASS/FAIL...")
        # Decide recipients based on validation result
        if (validation_df["Status"] == "FAIL").any():
            status_summary = "❌ FAIL – Discrepancies Found"
            recipients = recipient_list["fail"]
        else:
            status_summary = "✅ PASS – All KPIs Matched"
            recipients = recipient_list["pass"]

        # Build email HTML body (legacy summary template)
        body = build_email_template(status_summary, validation_df)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Ensure output dir exists
        os.makedirs("output", exist_ok=True)

        # Save final output as attachment
        file_path = f"output/Unified_Validation_Report_{timestamp}.xlsx"
        validation_df.to_excel(file_path, index=False)

        # Send email
        send_email(
            email_cfg,
            subject="Unified Dashboard Validation Report",
            body=body,
            to=recipients,
            attachments=[file_path],
        )
        logger.info("Summary email sent successfully (DataFrame mode).")
        return "Email sent successfully (DataFrame mode)"

    except Exception as e:
        logger.error(f"Error while sending report: {e}", exc_info=True)
        return f"Error occurred: {str(e)}"



