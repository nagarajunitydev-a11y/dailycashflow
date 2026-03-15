import threading
import time
from datetime import datetime
import email_service

def _run_scheduler():
    """Background loop to check the time and trigger the daily email at 21:00 (9:00 PM)."""
    last_sent_date = None
    
    while True:
        now = datetime.now()
        current_date_str = now.strftime("%Y-%m-%d")
        
        # Check if it's 21:00 (9 PM) and we haven't sent it today
        if now.hour == 21 and now.minute == 0:
            if last_sent_date != current_date_str:
                print(f"[{now}] Scheduler triggered: Sending Daily Report Email...")
                success, msg = email_service.send_daily_report_email(date_str=current_date_str, manual=False)
                if success:
                    last_sent_date = current_date_str
                else:
                    print(f"[{now}] Scheduler failed to send: {msg}")
                    # Keep trying if it failed? We can retry up to 5 times or wait 1 min and try again. 
                    # For simplicity, sleep and it will try again next minute if still 21:00.
        
        # Sleep for 30 seconds before checking again
        time.sleep(30)


def start_scheduler():
    """Initialize and start the background cron scheduler as a daemon thread."""
    t = threading.Thread(target=_run_scheduler, daemon=True)
    t.start()
    print("Background email scheduler started (target: 21:00).")
