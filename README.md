# Automated Email Reporter

A Python CLI for scheduled sales-style reports, without third-party data APIs or API keys. Python 3.11+ recommended. SMTP is a mail protocol, not a data API. Internet access is needed for web pages and SMTP; local CSV/Excel/SQLite processing works offline.

## Modules
- main.py: CLI orchestration, logging and exit status.
- config.py: environment configuration and directories.
- data_fetcher.py: CSV, XLSX, read-only SQLite, and simple HTML table ingestion.
- data_processor.py: strict validation, calendar periods, totals and category insights.
- pdf_generator.py: ReportLab PDF with KPIs, tables and a Matplotlib chart.
- email_sender.py: authenticated SMTP with TLS and PDF attachment.
- scheduler.py: foreground APScheduler cron scheduler.

## Install (Windows PowerShell, from this folder)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```
If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` instead of `python` throughout. On macOS/Linux use `python3 -m venv .venv` and `source .venv/bin/activate`.

## Configure email
Edit `.env`: set SMTP_HOST, SMTP_PORT (587 for STARTTLS), SMTP_USER, SMTP_PASSWORD, MAIL_FROM, RECIPIENTS (comma separated), MAIL_SUBJECT and MAIL_MESSAGE. For Gmail use your full address and a Google app password if your account permits it (typically requires 2-Step Verification); regular account passwords are not supported for this flow. Other providers may require different host and credentials; this implementation requires authenticated STARTTLS on port 587 or another provider-supported STARTTLS port. Some accounts disable app passwords; consult your provider or use an SMTP-compatible account that permits this method. Never commit `.env` or share credentials. Rotate any exposed password.

## Test without sending
```powershell
python main.py --period weekly --as-of 2026-12-29 --no-email
python main.py --period daily --as-of 2026-12-29 --no-email
```
Reports are written to `reports/`; logs to `logs/reporter.log`. `--as-of` is for testing; without it the current date in TIMEZONE is used. Daily = previous calendar day, weekly = previous Monday–Sunday, monthly = previous calendar month. End date is exclusive. No records in the period means failure and no email. The sample dataset is historical; update it for live runs.

## Send
After configuring SMTP, run `python main.py --period weekly --as-of 2026-12-29` to send the sample, or omit `--as-of` for the current completed period. Use `--no-email` for safe testing. The server accepting a message does not guarantee inbox delivery. Partial recipient rejection is logged as a failure, but some recipients may already have received it; check before retrying.

## Data sources
All sources require columns date, category, amount. Dates should be ISO YYYY-MM-DD (Excel date cells also work); amounts must be nonnegative numbers, categories nonempty. Invalid rows cause the entire report to fail, rather than silently sending incomplete results. Only these three columns are reported. CSV and Excel samples are in data/.
- CSV: SOURCE=csv and SOURCE_PATH=data/sales.csv.
- Excel: SOURCE=excel and SOURCE_PATH=data/sales.xlsx (first sheet).
- SQLite: SOURCE=sql, SOURCE_PATH=data/sales.db, SQL_QUERY=SELECT date, category, amount FROM sales. Use a trusted read-only SELECT; the database must already exist. Example to create a sample DB from CSV:
```powershell
python -c "import sqlite3,pandas as pd; c=sqlite3.connect('data/sales.db'); pd.read_csv('data/sales.csv').to_sql('sales',c,if_exists='replace',index=False); c.close()"
```
- Web: SOURCE=web, SOURCE_URL=https://... (a public page with a simple first HTML table and header row). Only static HTML tables are supported; JavaScript-rendered pages, merged cells, login and pagination are not supported. Use only pages you are permitted to scrape; respect terms and robots rules. Do not point at untrusted or internal URLs. Adapt the table selection and column mapping for other sites. Network errors fail the report.
- `--source csv|excel|sql|web` overrides SOURCE; SOURCE_PATH must match the chosen source.

## Schedule
```powershell
python scheduler.py --period daily --hour 8 --minute 0
python scheduler.py --period weekly --hour 8 --minute 0
python scheduler.py --period monthly --hour 8 --minute 0
```
Daily runs every day; weekly Monday; monthly on the first day. TIMEZONE defaults to Asia/Kolkata. Keep the process running and computer awake; Ctrl+C stops it. Jobs missed by more than one hour are skipped. Run only one scheduler per job to avoid duplicate mail.

For unattended Windows use Task Scheduler instead: Create Basic Task, choose daily/weekly/monthly, set time, Start a program = full path to `.venv\Scripts\python.exe`, arguments = `main.py --period daily` (or weekly/monthly), Start in = full project folder. Configure the computer to be awake and task to run under the account with access to the project and .env. Do not run both schedulers for the same job. OS scheduling uses the OS timezone; report periods use TIMEZONE. Use an appropriate service account and protect .env permissions.

## Troubleshooting
- Missing module: activate the venv and reinstall requirements.
- No records: check the completed period, timezone and source dates; use --as-of to test sample data.
- Invalid data: correct date, category and amount; no email is sent on validation failure.
- SMTP authentication error: verify host, username, app password and provider policy. Never print the password.
- Connection timeout: check network and SMTP port 587 access.
- PDF failure: check logs, disk space, write permissions and installed fonts. Built-in PDF fonts are intended for Latin text; register an appropriate font for other scripts.
- Scraping failure: verify permitted public URL and first table structure; dynamic sites require a different adapter.
- Reports and logs accumulate; archive or rotate them as appropriate. Avoid sensitive data in reports and restrict folder access.
