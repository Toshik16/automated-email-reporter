import argparse
import logging
from datetime import datetime
from zoneinfo import ZoneInfo
from config import LOGS, TIMEZONE
from data_fetcher import fetch_data
from data_processor import validate_data, analyze
from pdf_generator import generate_pdf
from email_sender import send_report


def main():
    parser = argparse.ArgumentParser(description='Generate and email a completed-period report')
    parser.add_argument('--period', choices=['daily','weekly','monthly'], default='daily')
    parser.add_argument('--source', choices=['csv','excel','web','sql'])
    parser.add_argument('--no-email', action='store_true', help='Generate PDF only')
    parser.add_argument('--as-of', help='Reference date YYYY-MM-DD for testing')
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s',
                        handlers=[logging.FileHandler(LOGS / 'reporter.log', encoding='utf-8'), logging.StreamHandler()])
    try:
        today = (datetime.strptime(args.as_of, '%Y-%m-%d').date() if args.as_of else
                 datetime.now(ZoneInfo(TIMEZONE)).date())
        logging.info('Starting %s report', args.period)
        data = validate_data(fetch_data(args.source))
        result = analyze(data, args.period, today)
        path = generate_pdf(result, args.period)
        logging.info('PDF generated: %s', path)
        if not args.no_email:
            send_report(path, args.period)
            logging.info('Email accepted by SMTP server')
        else:
            logging.info('Email skipped (--no-email)')
        return 0
    except Exception:
        logging.exception('Report failed; check source, configuration and SMTP settings')
        return 1

if __name__ == '__main__':
    raise SystemExit(main())
