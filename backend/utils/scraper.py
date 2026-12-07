import time
import re
import logging
import urllib.parse
import csv
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from retrying import retry

# Configure logging
logging.basicConfig(
    filename='scraper_log.txt',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logging.info("Loading scraper.py module")

def extract_email_from_text(text):
    """Extract the first email address from text, return 'NaN' if none found."""
    text = re.sub(r'\s*@\s*', '@', text)
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    matches = re.findall(email_pattern, text, re.IGNORECASE)
    return matches[0] if matches else "NaN"

def setup_driver():
    """Set up Chrome WebDriver with minimal options."""
    options = Options()
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36')
    try:
        chromedriver_path = 'C:/Users/HIBAh/chromedriver/chromedriver.exe'
        if not os.path.exists(chromedriver_path):
            logging.error(f"ChromeDriver not found at {chromedriver_path}")
            raise FileNotFoundError(f"ChromeDriver not found at {chromedriver_path}")
        service = Service(executable_path=chromedriver_path, log_output=os.path.join('data', 'chromedriver.log'))
        driver = webdriver.Chrome(service=service, options=options)
        logging.info("Chrome WebDriver initialized successfully")
        driver.set_page_load_timeout(60)  # Increased for CAPTCHA
        return driver
    except Exception as e:
        logging.error(f"Failed to initialize Chrome WebDriver: {e}")
        raise

@retry(stop_max_attempt_number=3, wait_fixed=15000)
def load_page(driver, url):
    """Load a webpage with retry logic."""
    try:
        logging.info(f"Attempting to load URL: {url}")
        driver.get(url)
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'div.g, div.tF2Cxc'))
        )
        logging.info("Page loaded successfully")
    except Exception as e:
        logging.warning(f"Page load failed: {e}")
        raise

def scrape_google_links(query: str, num_results: int = 50, max_pages: int = 5):
    """Scrape Google search results for LinkedIn links and emails."""
    logging.info(f"Starting scrape_google_links with query: {query}")
    sector_match = re.search(r'"([^"]+)"$', query)
    sector = sector_match.group(1) if sector_match else "NaN"
    
    results = []
    driver = None
    try:
        driver = setup_driver()
        for page in range(max_pages):
            start = page * 10
            encoded_query = urllib.parse.quote_plus(query)
            google_url = f"https://www.google.com/search?q={encoded_query}&start={start}"
            
            logging.info(f"Scraping page {page + 1}: {google_url}")
            
            try:
                load_page(driver, google_url)
                
                try:
                    consent_button = WebDriverWait(driver, 15).until(
                        EC.element_to_be_clickable((By.XPATH, '//button[contains(text(), "Accept all")]'))
                    )
                    consent_button.click()
                    time.sleep(5)  # Wait longer after consent
                    logging.info("Clicked consent button")
                except:
                    logging.info("No consent button found or already accepted")
                
                result_blocks = driver.find_elements(By.CSS_SELECTOR, 'div.g, div.tF2Cxc')
                logging.info(f"Found {len(result_blocks)} result blocks on page {page + 1}")
                
                for block in result_blocks:
                    try:
                        a_tag = block.find_element(By.CSS_SELECTOR, 'a')
                        link = a_tag.get_attribute("href")
                        
                        title_elem = block.find_element(By.CSS_SELECTOR, 'h3')
                        title = title_elem.text.strip() if title_elem else "NaN"
                        
                        description = block.find_element(By.CSS_SELECTOR, 'div.VwiC3b, div.s, span.aCOpRe')
                        description_html = description.get_attribute("outerHTML") if description else ""
                        
                        soup = BeautifulSoup(description_html, "html.parser")
                        text = soup.get_text(separator=" ", strip=True)
                        
                        email = extract_email_from_text(text)
                        
                        if link and link.startswith("http"):
                            result = {
                                'link': link,
                                'title': title,
                                'email': email,
                                'secteur': sector,
                                'description': text
                            }
                            results.append(result)
                            logging.info(f"Added result: {title}")
                            
                        if len(results) >= num_results:
                            logging.info(f"Reached maximum results: {len(results)}")
                            break
                            
                    except Exception as e:
                        logging.error(f"Error processing result block: {e}")
                        continue
                
                try:
                    next_button = driver.find_element(By.ID, 'pnnext')
                    if not next_button:
                        logging.info("No more pages to scrape")
                        break
                except:
                    logging.info("No next page button found")
                    break
                
                time.sleep(15)  # Increased delay for bot detection
                
            except Exception as e:
                logging.error(f"Failed to scrape page {page + 1}: {e}")
                break
                
    except Exception as e:
        logging.error(f"Scraping failed: {e}")
        raise
    finally:
        if driver:
            driver.quit()
            logging.info("Chrome WebDriver closed")
    
    if not results:
        logging.warning("No results scraped")
    
    csv_file = os.path.join('data', 'scrapped_data.csv')
    file_exists = os.path.isfile(csv_file)
    
    try:
        with open(csv_file, mode="a" if file_exists else "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=["link", "title", "email", "secteur", "description"])
            if not file_exists:
                writer.writeheader()
            writer.writerows(results)
        logging.info(f"Saved {len(results)} results to {csv_file}")
    except Exception as e:
        logging.error(f"Failed to write to CSV {csv_file}: {e}")
        raise
    
    return results