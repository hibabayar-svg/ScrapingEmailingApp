import csv
import re

def extract_name_from_email(email):
    """Extract the name from the email address, return 'NaN' if not possible."""
    if not email or email.lower() == "nan":
        return "NaN"
    
    try:
        # Extract the part before '@'
        name_part = email.split('@')[0].strip()
        # Clean the name: remove numbers, special characters, keep letters, spaces, and hyphens
        cleaned_name = re.sub(r'[^a-zA-Z\s-]', '', name_part)
        cleaned_name = re.sub(r'-+', ' ', cleaned_name).strip()
        return cleaned_name if cleaned_name else "NaN"
    except Exception as e:
        return "NaN"

def extract_location_from_email(email):
    """Extract location from email domain, return 'NaN' if not applicable."""
    if not email or email.lower() == "nan":
        return "NaN"
    
    try:
        domain = email.split('@')[1].lower()
        if domain == "gmail.fr":
            return "fr"
        elif domain.endswith(".tn"):
            return "tn"
        elif domain == "gmail.com":
            return "NaN"
        else:
            return "NaN"
    except Exception:
        return "NaN"

def extract_location_from_link(link):
    """Extract location from LinkedIn link based on subdomain, return 'NaN' if not applicable."""
    if not link or "linkedin.com/in/" not in link:
        return "NaN"
    
    try:
        # Extract the subdomain from the URL (e.g., fr.linkedin.com, is.linkedin.com)
        match = re.search(r'^(?:https?://)?([a-z]{2})\.linkedin\.com/in/', link)
        if match:
            subdomain = match.group(1)
            # Return the country code if it's a valid two-letter code, else NaN
            return subdomain if re.match(r'^[a-z]{2}$', subdomain) else "NaN"
        
        # If the link is www.linkedin.com or no subdomain, return NaN
        if "www.linkedin.com/in/" in link:
            return "NaN"
        return "NaN"
    except Exception:
        return "NaN"

def add_name_and_location_columns(input_csv, output_csv):
    """Add 'nom' and 'location' columns to the CSV by extracting from email and link."""
    with open(input_csv, newline='', encoding='utf-8') as infile, \
         open(output_csv, 'w', newline='', encoding='utf-8') as outfile:
        reader = csv.reader(infile, delimiter=',')
        writer = csv.writer(outfile, delimiter=',')
        
        # Read and update header
        header = next(reader)
        new_header = header + ['nom', 'location']
        writer.writerow(new_header)
        
        for row in reader:
            if len(row) < 3:
                continue
            link = row[0].strip()
            email = row[2].strip()  # Email is in column 3 (index 2)
            
            # Extract name from email
            name = extract_name_from_email(email)
            
            # Extract location from email
            location = extract_location_from_email(email)
            
            # If location is NaN, try extracting from link (if it's a LinkedIn link)
            if location == "NaN":
                location = extract_location_from_link(link)
            
            # Add the new columns to the row
            new_row = row + [name, location]
            writer.writerow(new_row)