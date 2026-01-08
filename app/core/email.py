import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from typing import List

def send_csv_email(
    to_emails: List[str],
    subject: str,
    body: str,
    csv_file_path: str,
    cc_emails: List[str] = None
):
    """
    Send email with CSV attachment
    
    Args:
        to_emails: List of recipient emails
        subject: Email subject
        body: Email body (plain text or HTML)
        csv_file_path: Path to CSV file
        cc_emails: Optional CC recipients
    
    Returns:
        bool: True if sent successfully
    """
    try:
        # Email configuration from environment variables
        smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        smtp_user = os.getenv("SMTP_USER")
        smtp_password = os.getenv("SMTP_PASSWORD")
        from_email = os.getenv("FROM_EMAIL", smtp_user)
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = from_email
        msg['To'] = ", ".join(to_emails)
        msg['Subject'] = subject
        
        if cc_emails:
            msg['Cc'] = ", ".join(cc_emails)
        
        # Add body
        msg.attach(MIMEText(body, 'html'))
        
        # Attach CSV
        with open(csv_file_path, 'rb') as f:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(f.read())
        
        encoders.encode_base64(part)
        filename = os.path.basename(csv_file_path)
        part.add_header('Content-Disposition', f'attachment; filename={filename}')
        msg.attach(part)
        
        # Send email
        all_recipients = to_emails + (cc_emails or [])
        
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.starttls()
            server.login(smtp_user, smtp_password)
            server.send_message(msg)
        
        print(f"Email sent to {', '.join(to_emails)}")
        return True
        
    except Exception as e:
        print(f"Error sending email: {e}")
        return False