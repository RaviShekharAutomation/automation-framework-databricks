from datetime import datetime
def build_email_template(status_summary, validation_df):
    # Convert validation_df to HTML
    html_table = validation_df.to_html(index=False, escape=False)

    # Add PASS/FAIL colored badges
    html_colored = html_table.replace(
        "<td>PASS</td>",
        '<td style="color: white; background-color: #28a745; font-weight: bold; text-align:center;">PASS</td>'
    ).replace(
        "<td>FAIL</td>",
        '<td style="color: white; background-color: #dc3545; font-weight: bold; text-align:center;">FAIL</td>'
    )

    # Summary counts
    total = len(validation_df)
    passed = (validation_df["Status"] == "PASS").sum()
    failed = (validation_df["Status"] == "FAIL").sum()

    # Date
    today = datetime.now().strftime("%d %B %Y")

    # Main HTML Layout
    return f"""
    <html>
    <body style="font-family: Arial; font-size: 14px; color:#202124;">

        <!-- IndiGo Logo -->
        <div style="text-align:center; margin-bottom:20px;">
            <img src="https://www.goindigo.in/content/dam/s6web/in/en/assets/logo/IndiGo_logo_2x.png" 
            :inline-block; width:150px; height:auto; margin-bottom:20px;"
            alt="IndiGo Logo" 
            style="width:150px; margin-bottom:20px;">
 
        </div>

        <p>Dear Team,</p>

        <p>Please find below the <b>Unify Cx App Dashboard Validation Report.</b>.</p>

        <!-- Validation Date -->
        <p style="font-size:14px; margin-top:-5px;">
            <b>Validation Date:</b> {today}
        </p>

        <!-- Overall Status -->
        <p style="font-size:16px; font-weight:bold;">
            Overall Status:
            <span style="color:{'green' if 'PASS' in status_summary else 'red'};">
                {status_summary}
            </span>
        </p>

        <!-- Pass Fail Summary -->
        <div style="
            padding:10px;
            border-radius:8px;
            background:#eef2f7;
            display:inline-block;
            margin-bottom:15px;">

            <span style="font-size:15px;">
                📊 <b>Summary:</b>
                🟢 PASS: <b>{passed}</b> / {total} |
                🔴 FAIL: <b>{failed}</b> / {total}
            </span>
        </div>

        <div style="
            border: 1px solid #d0d0d0;
            padding: 14px;
            border-radius: 8px;
            background: #f8f9fa;
            margin-top: 18px;">

            <h3 style="margin-bottom:10px;">Validation Summary Details</h3>

            <table style="
                border-collapse: collapse;
                width: 100%;
                font-size: 13px;">

                <thead>
                    <tr style="background-color:#003366; color:white; text-align:left;">
                        {" ".join([f'<th style="padding: 8px; border:1px solid #ccc;">{col}</th>' for col in validation_df.columns])}
                    </tr>
                </thead>

                <tbody>
                    {html_colored.split("<tbody>")[1].split("</tbody>")[0]}
                </tbody>

            </table>
        </div>

        <p style="margin-top: 25px;">Regards,<br>
        <b>Ravi Gupta </b><br>
        <b>Sr Automation/Data QA Engineer</b><br>
        <b>IndiGo Airlines</b></p>

    </body>
    </html>
    """
