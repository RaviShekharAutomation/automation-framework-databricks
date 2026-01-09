import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication


def send_email(email_cfg,subject, body, to, attachments=None,):
    # sender = "anonyumus.ravi@gmail.com"
    # app_password = "qvfkhjnlxktfigtx"  # env variable recommended

    sender = "anonyumus.ravi@gmail.com"
    app_password = "qvfkhjnlxktfiqtx"  # remove spaces between characters

    msg = MIMEMultipart()
    msg["From"] = sender
    msg["To"] = ", ".join(to)
    msg["Subject"] = subject

    msg.attach(MIMEText(body, "html"))

    # Attach files
    if attachments:
        for file_path in attachments:
            with open(file_path, "rb") as f:
                part = MIMEApplication(f.read(), Name=file_path)
            part['Content-Disposition'] = f'attachment; filename="{file_path}"'
            msg.attach(part)

    # Outlook SMTP
    with smtplib.SMTP(email_cfg["smtp_server"], email_cfg["port"]) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        passwords = app_password.strip() #<--- REMOVE hidden spaces/newline
        server.login(sender,passwords)
        server.send_message(msg)



