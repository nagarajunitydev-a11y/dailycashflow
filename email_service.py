import smtplib
from email.message import EmailMessage
import os
from datetime import datetime
from config import EMAIL_CONFIG
import database
import pdf_export

def send_daily_report_email(date_str=None, manual=False):
    """
    Generate PDF for the given date and send it to the configured email.
    If date_str is None, uses today's date.
    Returns: (bool, str) -> (success, message)
    """
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")

    # 1. Fetch data
    try:
        cf_data = database.get_daily_cash_flow(date_str)
        if not cf_data or not cf_data.get("transactions"):
            # Optional: Decide if we want to send empty reports. We'll generate an empty one.
            pass
            
        # 2. Generate PDF using existing logic
        # For full daily flow, we use the list layout
        transactions = cf_data.get("transactions", [])
        
        pdf_path = pdf_export.export_reports_list_pdf(transactions, selected_date=date_str)
        
        if not os.path.exists(pdf_path):
            return False, "Failed to generate PDF document."

        # 3. Create Email
        msg = EmailMessage()
        msg['Subject'] = f"Daily Cash Flow Report - {date_str}"
        msg['From'] = EMAIL_CONFIG["sender_email"]
        msg['To'] = EMAIL_CONFIG["recipient_email"]
        
        body = f"Please find the attached Daily Cash Flow Report for {date_str}.\n\n"
        body += "Summary:\n"
        body += f"- Opening Balance: ₹{cf_data.get('OpeningBalance', 0):,.2f}\n"
        body += f"- Total Income: ₹{cf_data.get('TotalIncome', 0):,.2f}\n"
        body += f"- Total Expense: ₹{cf_data.get('TotalExpense', 0):,.2f}\n"
        body += f"- Closing Balance: ₹{cf_data.get('ClosingBalance', 0):,.2f}\n"

        msg.set_content(body)

        with open(pdf_path, 'rb') as f:
            pdf_data = f.read()
            msg.add_attachment(pdf_data, maintype='application', subtype='pdf', filename=os.path.basename(pdf_path))

        # 4. Send Email
        # We handle dummy credentials gracefully instead of crashing
        if "your_email@gmail.com" in EMAIL_CONFIG["sender_email"]:
            print("SIMULATION MODE: Email not sent because dummy credentials are still present in config.py.")
            if manual:
                return True, "Report generated locally! (Simulation: configure config.py for real emailing)"
            return True, "Simulation email skipped."

        with smtplib.SMTP(EMAIL_CONFIG["smtp_server"], EMAIL_CONFIG["smtp_port"]) as server:
            server.starttls()
            server.login(EMAIL_CONFIG["sender_email"], EMAIL_CONFIG["sender_password"])
            server.send_message(msg)
            
        print(f"[{datetime.now()}] Successfully emailed report to {EMAIL_CONFIG['recipient_email']}")
        return True, "Report sent successfully."
        
    except Exception as e:
        err = f"Failed to send report: {str(e)}"
        print(err)
        return False, err
