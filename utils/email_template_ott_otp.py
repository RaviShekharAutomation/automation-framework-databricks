from datetime import datetime


def build_html_template(
        report_title,
        runtimestamp,
        results,
        pass_count,
        fail_count
):
    total = pass_count + fail_count
    overall_status = "PASS" if fail_count == 0 else "FAIL"
    overall_color = "green" if fail_count == 0 else "red"

    rows_html = ""
    for r in results:
        status = r["status"].upper()
        status_color = "#28a745" if status == "PASS" else "#dc3545"

        difference = "-"
        if str(r["source"]).replace(".", "", 1).isdigit() and str(r["target"]).replace(".", "", 1).isdigit():
            difference = round(abs(float(r["source"]) - float(r["target"])), 2)

        rows_html += f"""
        <tr>
            <td style="padding:8px;border:1px solid #ccc;">{r['metric']}</td>
            <td style="padding:8px;border:1px solid #ccc;text-align:center;">{r['source']}</td>
            <td style="padding:8px;border:1px solid #ccc;text-align:center;">{r['target']}</td>
            <td style="padding:8px;border:1px solid #ccc;text-align:center;">{difference}</td>
            <td style="padding:8px;border:1px solid #ccc;text-align:center;
                font-weight:bold;color:white;background:{status_color};">
                {status}
            </td>
        </tr>
        """

    return f"""
    <html>
    <body style="margin:0;padding:0;background:#ffffff;font-family:Arial;font-size:14px;color:#202124;">

        <!-- Outer Center Wrapper -->
        <div style="width:100%;display:flex;justify-content:center;">

            <!-- Fixed Width Container -->
            <div style="
                width:100%;
                max-width:700px;
                padding:20px;
            ">

                <!-- Logo -->
                <div style="text-align:center;margin-bottom:20px;">
                    <img src="https://www.goindigo.in/content/dam/s6web/in/en/assets/logo/IndiGo_logo_2x.png"
                        style="width:150px;" alt="IndiGo Logo">
                </div>

                <p>Dear Team,</p>

                <p>Please find below the <b>{report_title}</b>.</p>

                <p><b>Validation DateTime:</b> {runtimestamp}</p>

                <p style="font-size:16px;font-weight:bold;">
                    Overall Status:
                    <span style="color:{overall_color};">{overall_status}</span>
                </p>

                <!-- Summary -->
                <div style="padding:10px;border-radius:8px;background:#eef2f7;
                    display:inline-block;margin-bottom:15px;">
                    📊 <b>Summary:</b>
                    🟢 PASS: <b>{pass_count}</b> / {total} |
                    🔴 FAIL: <b>{fail_count}</b> / {total}
                </div>

                <!-- Table -->
                <div style="border:1px solid #d0d0d0;padding:14px;
                    border-radius:8px;background:#f8f9fa;margin-top:18px;">

                    <h3 style="margin-bottom:10px;">Validation Summary Details</h3>

                    <table style="border-collapse:collapse;width:100%;font-size:13px;">
                        <thead>
                            <tr style="background:#003366;color:white;">
                                <th style="padding:8px;border:1px solid #ccc;">Metric</th>
                                <th style="padding:8px;border:1px solid #ccc;">Source</th>
                                <th style="padding:8px;border:1px solid #ccc;">Target</th>
                                <th style="padding:8px;border:1px solid #ccc;">Diff</th>
                                <th style="padding:8px;border:1px solid #ccc;">Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            {rows_html}
                        </tbody>
                    </table>
                </div>

                <p style="margin-top:25px;">
                    Regards,<br>
                    <b>Ravi Gupta</b><br>
                    Sr Automation/Data QA Engineer<br>
                    IndiGo Airlines
                </p>

            </div>
        </div>
    </body>
    </html>
    """
