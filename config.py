import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / '.env')
DATA = ROOT / 'data'
REPORTS = ROOT / 'reports'
LOGS = ROOT / 'logs'
for folder in (DATA, REPORTS, LOGS):
    folder.mkdir(exist_ok=True)

def env(name, default=''):
    return os.getenv(name, default).strip()

SMTP_HOST = env('SMTP_HOST', 'smtp.gmail.com')
SMTP_PORT = int(env('SMTP_PORT', '587'))
SMTP_USER = env('SMTP_USER')
SMTP_PASSWORD = env('SMTP_PASSWORD')
MAIL_FROM = env('MAIL_FROM', SMTP_USER)
RECIPIENTS = [x.strip() for x in env('RECIPIENTS').split(',') if x.strip()]
MAIL_SUBJECT = env('MAIL_SUBJECT', 'Automated performance report')
MAIL_MESSAGE = env('MAIL_MESSAGE', 'Please find the scheduled report attached.')
REPORT_TITLE = env('REPORT_TITLE', 'Business Performance Report')
SOURCE = env('SOURCE', 'csv')
SOURCE_PATH = env('SOURCE_PATH', 'data/sales.csv')
SOURCE_URL = env('SOURCE_URL')
SQL_QUERY = env('SQL_QUERY', 'SELECT date, category, amount FROM sales')
TIMEZONE = env('TIMEZONE', 'Asia/Kolkata')
