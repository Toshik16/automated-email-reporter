import smtplib
import ssl
from email.message import EmailMessage
from config import SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, MAIL_FROM, RECIPIENTS, MAIL_SUBJECT, MAIL_MESSAGE


def send_report(path, period):
    if not all((SMTP_USER, SMTP_PASSWORD, MAIL_FROM, RECIPIENTS)):
        raise ValueError('Configure SMTP_USER, SMTP_PASSWORD, MAIL_FROM and RECIPIENTS in .env.')
    msg = EmailMessage()
    msg['From'] = MAIL_FROM
    msg['To'] = ', '.join(RECIPIENTS)
    msg['Subject'] = f'{MAIL_SUBJECT} - {period.title()}'
    msg.set_content(MAIL_MESSAGE)
    msg.add_attachment(path.read_bytes(), maintype='application', subtype='pdf', filename=path.name)
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=30) as smtp:
        smtp.ehlo()
        smtp.starttls(context=ssl.create_default_context())
        smtp.ehlo()
        smtp.login(SMTP_USER, SMTP_PASSWORD)
        refused = smtp.send_message(msg)
        if refused:
            raise RuntimeError('Some recipients were refused; others may have received the report.')
