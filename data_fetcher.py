import sqlite3
from contextlib import closing
from pathlib import Path
import pandas as pd
import requests
from bs4 import BeautifulSoup
from config import ROOT, SOURCE, SOURCE_PATH, SOURCE_URL, SQL_QUERY


def fetch_data(source=None):
    source = (source or SOURCE).lower()
    path = Path(SOURCE_PATH)
    if not path.is_absolute():
        path = ROOT / path
    if source in ('csv', 'excel', 'sql') and not path.is_file():
        raise FileNotFoundError(f'Source file not found: {path}')
    if source == 'csv':
        return pd.read_csv(path)
    if source == 'excel':
        return pd.read_excel(path, engine='openpyxl')
    if source == 'sql':
        # Read-only SQLite connection; use a trusted SELECT query.
        with closing(sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)) as conn:
            return pd.read_sql_query(SQL_QUERY, conn)
    if source == 'web':
        if not SOURCE_URL.startswith(('https://', 'http://')):
            raise ValueError('Set SOURCE_URL to a public HTML table page.')
        response = requests.get(SOURCE_URL, timeout=30, headers={'User-Agent': 'EmailReporter/1.0'})
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        table = soup.find('table')
        if table is None:
            raise ValueError('No HTML table found on the page.')
        rows = [[cell.get_text(' ', strip=True) for cell in row.find_all(['th', 'td'])]
                for row in table.find_all('tr')]
        if len(rows) < 2 or not rows[0]:
            raise ValueError('HTML table has no data rows.')
        if any(len(row) != len(rows[0]) for row in rows[1:]):
            raise ValueError('HTML table must have a simple rectangular layout.')
        return pd.DataFrame(rows[1:], columns=rows[0])
    raise ValueError(f'Unsupported source: {source}')
