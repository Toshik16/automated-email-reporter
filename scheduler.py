"""Foreground scheduler; keep running or use an OS scheduler instead."""
import argparse
import subprocess
import sys
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from apscheduler.schedulers.blocking import BlockingScheduler
from config import ROOT, TIMEZONE


def run_report(period):
    subprocess.run([sys.executable, str(ROOT / 'main.py'), '--period', period], cwd=ROOT, check=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--period', choices=['daily','weekly','monthly'], default='daily')
    p.add_argument('--hour', type=int, default=8)
    p.add_argument('--minute', type=int, default=0)
    args = p.parse_args()
    if not (0 <= args.hour <= 23 and 0 <= args.minute <= 59):
        p.error('Invalid hour or minute')
    scheduler = BlockingScheduler(timezone=ZoneInfo(TIMEZONE))
    options = dict(hour=args.hour, minute=args.minute)
    if args.period == 'weekly':
        options['day_of_week'] = 'mon'
    elif args.period == 'monthly':
        options['day'] = 1
    scheduler.add_job(run_report, 'cron', args=[args.period], max_instances=1,
                      coalesce=True, misfire_grace_time=3600, **options)
    print(f'Scheduling {args.period} reports at {args.hour:02}:{args.minute:02} {TIMEZONE}. Ctrl+C to stop.')
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        pass

if __name__ == '__main__':
    main()
