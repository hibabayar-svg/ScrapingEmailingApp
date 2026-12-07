import pandas as pd
import numpy as np
from deep_translator import GoogleTranslator
import smtplib
from email.mime.text import MIMEText
import time
import logging

# Configure logging to track module loading and email activity
logging.basicConfig(
    filename='email_log.txt',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Log that the emailer module is loaded
logging.info("Loading emailer.py module")

language_map = {
    'fr': 'fr', 'de': 'de', 'it': 'it', 'es': 'es', 'nl': 'nl', 'be': 'fr',
    'at': 'de', 'ch': 'de', 'dk': 'da', 'fi': 'fi', 'se': 'sv', 'no': 'no',
    'ie': 'en', 'pt': 'pt', 'pl': 'pl', 'tn': 'ar', 'dz': 'ar', 'ma': 'ar'
}

def translate_text(text, target_language):
    """Translate text to the target language, return original if translation fails."""
    if target_language == 'en' or not target_language:
        return text
    try:
        translator = GoogleTranslator(source='en', target=target_language)
        translated = translator.translate(text)
        return translated.strip() if translated else text
    except Exception as e:
        logging.error(f"Translation failed for language {target_language}: {e}")
        return text

def generate_email_content(row, config):
    """Generate email subject and body based on row data and config."""
    name = row['nom'] if pd.notna(row['nom']) else "Valued Contact"
    sector = row['secteur'] if pd.notna(row['secteur']) else None
    location = row['location'] if pd.notna(row['location']) else None
    score = row['score']
    target_language = language_map.get(location, 'en')
    
    if 110 <= score < 111:
        subject = f"Exclusive Opportunity for {name} in {location.upper()}"
        body = f"""
Dear {name},

We are excited to connect with you, a {sector} professional based in {location.upper()}.
Our new initiative is tailored for experts like you in Europe.
Would you be interested in exploring this opportunity?

Best regards,
{config['company_name']}

To unsubscribe, click here: {config['unsubscribe_link']}
{config['company_name']}, {config['company_address']}
"""
    elif 100 <= score < 101:
        subject = f"Opportunity for {name} in {sector}"
        body = f"""
Dear {name},

As a {sector} professional, your expertise is highly valued.
We have an exciting opportunity that aligns with your skills.
Let us know if you'd like to learn more!

Best regards,
{config['company_name']}

To unsubscribe, click here: {config['unsubscribe_link']}
{config['company_name']}, {config['company_address']}
"""
    else:
        subject = f"Join Our Network, {name}"
        body = f"""
Dear {name},

We're building a network of professionals and would love to include you.
Please reply if you're interested in learning more.

Best regards,
{config['company_name']}

To unsubscribe, click here: {config['unsubscribe_link']}
{config['company_name']}, {config['company_address']}
"""
    
    return translate_text(subject.strip(), target_language), translate_text(body.strip(), target_language), target_language

def send_emails(csv_path, config):
    """Send emails to contacts in the CSV file using the provided config."""
    logging.info(f"Starting send_emails with CSV: {csv_path}")
    try:
        df = pd.read_csv(csv_path)
        df = df.replace(['', 'nan'], np.nan)
    except Exception as e:
        logging.error(f"Failed to read CSV {csv_path}: {e}")
        raise
    
    for index, row in df.iterrows():
        email = row['email']
        try:
            subject, body, target_language = generate_email_content(row, config)
            msg = MIMEText(body)
            msg['Subject'] = subject
            msg['From'] = config['sender_email']
            msg['To'] = email
            
            with smtplib.SMTP('smtp.gmail.com', 587) as server:
                server.starttls()
                server.login(config['sender_email'], config['sender_password'])
                server.sendmail(config['sender_email'], email, msg.as_string())
            
            logging.info(f"Email sent to {email} in {target_language}\nSubject: {subject}\nBody:\n{body}")
            time.sleep(1)
        except Exception as e:
            logging.error(f"Failed to send email to {email}: {e}")