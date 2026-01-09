from powerBi_Automation.utils.logger_excel import log_execution
from powerBi_Automation.email.email_reporter import send_validation_report
from powerBi_Automation.services.ott_otp_powerbi_services import execute_ott_otp_services


def execute_validation_ott_otp(EMAIL_CONFIG,run_config, POWERBI_CONFIG, CHROME_CONFIG_PATH):
    """
    Core execution logic
    Can be called from scheduler OR main.py
    """

    today_html, yesterday_html, today_status, yesterday_status = execute_ott_otp_services(
        run_config, POWERBI_CONFIG, CHROME_CONFIG_PATH
    )

    excel_log = log_execution(today_status, yesterday_status)

    send_validation_report(
        EMAIL_CONFIG,
        today_html=today_html,
        yesterday_html=yesterday_html,
        today_status=today_status,
        yesterday_status=yesterday_status,
        attachments=[excel_log]
    )