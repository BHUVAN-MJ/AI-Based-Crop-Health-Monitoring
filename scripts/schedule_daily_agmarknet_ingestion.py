"""
Daily AGMARKNET Mandi Data Collection Scheduler
===============================================
Configures and runs daily ingestion of genuine government market arrival data 
from data.gov.in (Resource ID: 9ef84268-d588-465a-a308-a864a43d0070).

Schedule Target:
  - 20:00 IST (8:00 PM Indian Standard Time) = 14:30 UTC daily.
  - Matches the standard daily publishing window for Indian APMC Mandi closing rates.

Operational Modes:
  - python scripts/schedule_daily_agmarknet_ingestion.py --status
      Displays target schedule, next scheduled run, and ingestion log history.
  - python scripts/schedule_daily_agmarknet_ingestion.py --run-now
      Executes an immediate daily ingestion cycle.
  - python scripts/schedule_daily_agmarknet_ingestion.py --daemon
      Runs an in-process daemon that sleeps and triggers daily at 20:00 IST.
"""

import os
import sys
import time
import argparse
import subprocess
from datetime import datetime, timezone, timedelta

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LOG_FILE = os.path.join(BASE_DIR, "logs", "market_ingestion.log")
INGEST_SCRIPT = os.path.join(BASE_DIR, "scripts", "ingest_official_agmarknet_api.py")
IST_OFFSET = timedelta(hours=5, minutes=30)
TARGET_HOUR_IST = 20
TARGET_MINUTE_IST = 0


def get_current_ist():
    """Returns the current timezone-aware datetime in IST."""
    return datetime.now(timezone.utc) + IST_OFFSET


def get_next_run_ist():
    """Calculates next upcoming 20:00 IST timestamp."""
    now_ist = get_current_ist()
    target_today = now_ist.replace(hour=TARGET_HOUR_IST, minute=TARGET_MINUTE_IST, second=0, microsecond=0)
    if now_ist >= target_today:
        return target_today + timedelta(days=1)
    return target_today


def run_ingestion_job(use_cached_raw=False):
    """Executes the official AGMARKNET ingestion script as a subprocess."""
    print(f"\n[{get_current_ist().strftime('%Y-%m-%d %H:%M:%S IST')}] Triggering daily AGMARKNET ingestion...")
    cmd = [sys.executable, INGEST_SCRIPT]
    if use_cached_raw:
        cmd.append("--use-cached-raw")
    
    env = os.environ.copy()
    proc = subprocess.run(cmd, env=env, cwd=BASE_DIR, capture_output=True, text=True)
    
    if proc.returncode == 0:
        print("[Scheduler] Ingestion completed successfully.")
        print(proc.stdout)
    else:
        print(f"[Scheduler Warning] Ingestion exited with code {proc.returncode}.")
        if proc.stdout:
            print(proc.stdout)
        if proc.stderr:
            print(proc.stderr)
    return proc.returncode


def show_status():
    """Prints status of the daily scheduler and recent ingestion audit logs."""
    now_ist = get_current_ist()
    next_run = get_next_run_ist()
    diff = next_run - now_ist
    diff_hours = int(diff.total_seconds() // 3600)
    diff_mins = int((diff.total_seconds() % 3600) // 60)

    print("=" * 68)
    print("DAILY AGMARKNET INGESTION SCHEDULER STATUS")
    print("=" * 68)
    print(f"Target Cadence         : Daily at 20:00 IST (8:00 PM IST) / 14:30 UTC")
    print(f"Current System Time    : {now_ist.strftime('%Y-%m-%d %H:%M:%S IST')}")
    print(f"Next Scheduled Run     : {next_run.strftime('%Y-%m-%d %H:%M:%S IST')}")
    print(f"Time Until Next Run    : {diff_hours} hours, {diff_mins} minutes")
    print(f"Ingestion Script Path  : {INGEST_SCRIPT}")
    print(f"Persistent Audit Log   : {LOG_FILE}")
    print("-" * 68)

    if os.path.exists(LOG_FILE):
        print("Recent Ingestion History (Last 5 log entries):")
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                lines = [line.strip() for line in f if line.strip()]
            for l in lines[-5:]:
                print(f"  {l}")
        except Exception as e:
            print(f"  Could not read log file: {e}")
    else:
        print("No ingestion log file found yet.")
    print("=" * 68)


def run_daemon():
    """Runs continuous background loop waking up daily at 20:00 IST."""
    print("=" * 68)
    print("STARTING IN-PROCESS AGMARKNET DAILY SCHEDULER DAEMON")
    print("=" * 68)
    print("Target: Daily at 20:00 IST. Press Ctrl+C to terminate.")

    while True:
        now_ist = get_current_ist()
        next_run = get_next_run_ist()
        sleep_seconds = (next_run - now_ist).total_seconds()
        print(f"[{now_ist.strftime('%Y-%m-%d %H:%M:%S IST')}] Sleeping for {int(sleep_seconds)} seconds until {next_run.strftime('%Y-%m-%d %H:%M:%S IST')}...")
        
        # Sleep until scheduled time
        time.sleep(max(1.0, sleep_seconds))
        
        # Execute job
        run_ingestion_job()


def main():
    parser = argparse.ArgumentParser(description="Daily AGMARKNET Mandi Ingestion Scheduler (8 PM IST)")
    parser.add_argument("--status", action="store_true", help="Show scheduler status and next run time")
    parser.add_argument("--run-now", action="store_true", help="Trigger an immediate ingestion run")
    parser.add_argument("--use-cached-raw", action="store_true", help="Use cached government payload if API key is not yet set")
    parser.add_argument("--daemon", action="store_true", help="Run as long-running scheduler daemon")
    args = parser.parse_args()

    if args.run_now:
        code = run_ingestion_job(use_cached_raw=args.use_cached_raw)
        sys.exit(code)
    elif args.daemon:
        run_daemon()
    else:
        show_status()


if __name__ == "__main__":
    main()

