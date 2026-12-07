import pandas as pd
import csv
import logging
import re
import smtplib
import dns.resolver
import socket

# Configure logging
logging.basicConfig(
    filename='email_checker_log.txt',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# 🔧 Configuration SMTP
SMTP_PORT = 25
SMTP_TIMEOUT = 10

logging.info("Loading email_checker.py module")

def extract_email_from_text(text):
    """Extract the first email address from text, return None if none found."""
    if not text or pd.isna(text):
        return None
    text = re.sub(r'\s*@\s*', '@', str(text))
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    matches = re.findall(email_pattern, text, re.IGNORECASE)
    return matches[0] if matches else None

def check_mx_record(email, domain_mx_cache=None):
    """Check if an email domain has valid MX records and return the MX host."""
    if domain_mx_cache is None:
        domain_mx_cache = {}
    
    if not email or '@' not in email:
        return False, None
    
    domain = email.split('@')[1]
    if domain in domain_mx_cache:
        return domain_mx_cache[domain], domain_mx_cache.get(f"{domain}_mx_host")
    
    try:
        answers = dns.resolver.resolve(domain, 'MX')
        mx_host = answers[0].exchange.to_text().rstrip('.')
        domain_mx_cache[domain] = True
        domain_mx_cache[f"{domain}_mx_host"] = mx_host
        return True, mx_host
    except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers):
        domain_mx_cache[domain] = False
        domain_mx_cache[f"{domain}_mx_host"] = None
        return False, None
    except Exception as e:
        logging.error(f"Error checking MX for {email}: {e}")
        return False, None

def check_smtp(email, mx_host):
    """Verify if an email is deliverable via SMTP."""
    if not mx_host:
        return False
    
    try:
        server = smtplib.SMTP(mx_host, SMTP_PORT, timeout=SMTP_TIMEOUT)
        server.set_debuglevel(0)
        server.helo("example.com")
        server.mail("test@example.com")  # Dummy sender address
        code, _ = server.rcpt(email)     # Recipient address to verify
        server.quit()
        logging.info(f"SMTP check for {email}: Code {code}")
        return code == 250
    except (socket.gaierror, smtplib.SMTPServerDisconnected, smtplib.SMTPConnectError, smtplib.SMTPRecipientsRefused) as e:
        logging.error(f"SMTP error for {email}: {e}")
        return False
    except Exception as e:
        logging.error(f"General SMTP error for {email}: {e}")
        return False

def process_emails_and_deduplicate(input_csv):
    """Read CSV, extract emails from link/title for NaN, and deduplicate by email."""
    try:
        with open(input_csv, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            try:
                header = next(reader)  # Get header
            except StopIteration:
                logging.error(f"CSV file {input_csv} is empty")
                raise ValueError(f"CSV file {input_csv} is empty")
            
            rows = []
            for row in reader:
                if len(row) <= 2:
                    logging.warning(f"Skipping invalid row: {row}")
                    continue
                
                email = row[2]  # Email is in column 3
                link = row[0]   # Link is in column 1
                title = row[1]  # Title is in column 2
                
                # If email is NaN or empty, try extracting from link
                if not email or email.lower() == 'nan':
                    email = extract_email_from_text(link)
                    logging.info(f"Extracted email from link: {email} for row {row}")
                
                # If still NaN or empty, try extracting from title
                if not email or email.lower() == 'nan':
                    email = extract_email_from_text(title)
                    logging.info(f"Extracted email from title: {email} for row {row}")
                
                # Update row with extracted email (or NaN if none found)
                row[2] = email if email else 'NaN'
                rows.append(row)
        
        # Deduplicate by email
        seen_emails = set()
        unique_rows = []
        for row in rows:
            email = row[2]
            if email.lower() != 'nan' and email not in seen_emails:
                seen_emails.add(email)
                unique_rows.append(row)
            elif email.lower() == 'nan':
                unique_rows.append(row)  # Keep NaN rows for now
        
        return header, unique_rows
    
    except FileNotFoundError:
        logging.error(f"CSV file {input_csv} not found")
        raise FileNotFoundError(f"CSV file {input_csv} not found")
    except Exception as e:
        logging.error(f"Error reading CSV {input_csv}: {e}")
        raise

def filter_deliverable_emails(input_csv, output_csv):
    """Filter deliverable emails after extracting from link/title and deduplicating."""
    logging.info(f"Starting filter_deliverable_emails: {input_csv} -> {output_csv}")
    try:
        header, rows = process_emails_and_deduplicate(input_csv)
        if not rows:
            logging.warning(f"No valid rows found in {input_csv}")
            with open(output_csv, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(header)
            return
        
        domain_mx_cache = {}
        filtered_rows = []
        for row in rows:
            email = row[2] if len(row) > 2 else None
            if email and email.lower() != 'nan':
                # Check MX records first
                mx_valid, mx_host = check_mx_record(email, domain_mx_cache)
                if mx_valid:
                    # Check SMTP if MX is valid
                    if check_smtp(email, mx_host):
                        filtered_rows.append(row)
                        logging.info(f"Deliverable email: {email}")
                    else:
                        logging.info(f"Non-deliverable email (SMTP failed): {email}")
                else:
                    logging.info(f"Non-deliverable email (no MX): {email}")
            else:
                logging.info(f"Skipping non-deliverable or NaN email: {email}")
        
        with open(output_csv, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(header)
            writer.writerows(filtered_rows)
        
        logging.info(f"Filtered {len(filtered_rows)} deliverable emails to {output_csv}")
    except ValueError as e:
        logging.error(f"Error in filter_deliverable_emails: {e}")
        raise
    except Exception as e:
        logging.error(f"Unexpected error in filter_deliverable_emails: {e}")
        raise