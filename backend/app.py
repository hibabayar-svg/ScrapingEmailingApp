from flask import Flask, request, jsonify
from flask_cors import CORS
import jwt
import bcrypt
from datetime import datetime, timedelta, UTC
from config import Config
from models import Database
import os
from dotenv import load_dotenv
from google.oauth2 import id_token
from google.auth.transport.requests import Request
import csv
import logging
# Load environment variables
load_dotenv()

# Debug: Print loaded environment variables
print(f"SECRET_KEY: {os.environ.get('SECRET_KEY')}")
print(f"GOOGLE_CLIENT_ID: {os.environ.get('GOOGLE_CLIENT_ID')}")

# Import utils modules
try:
    from utils.scraper import scrape_google_links
    print("Imported scrape_google_links successfully")
except ImportError as e:
    print(f"ImportError for scrape_google_links: {e}")
    raise
try:
    from utils.email_checker import filter_deliverable_emails
    print("Imported filter_deliverable_emails successfully")
except ImportError as e:
    print(f"ImportError for filter_deliverable_emails: {e}")
    raise
try:
    from utils.segmenter import add_name_and_location_columns
    print("Imported add_name_and_location_columns successfully")
except ImportError as e:
    print(f"ImportError for add_name_and_location_columns: {e}")
    raise
try:
    from utils.scorer import score_data
    print("Imported score_data successfully")
except ImportError as e:
    print(f"ImportError for score_data: {e}")
    raise
try:
    from utils.emailer import send_emails
    print("Imported send_emails successfully")
except ImportError as e:
    print(f"ImportError for send_emails: {e}")
    raise

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "http://localhost:3000"}})
app.config.from_object(Config)

def generate_token(user_id):
    """Generate a JWT token for a user."""
    payload = {
        'user_id': user_id,
        'exp': datetime.now(UTC) + timedelta(hours=24)
    }
    return jwt.encode(payload, app.config['SECRET_KEY'], algorithm='HS256')

@app.route('/api/register', methods=['POST'])
def register():
    """Register a new user with email and password."""
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({'error': 'Email and password are required'}), 400
    
    db = Database()
    user = db.get_user_by_email(email)
    if user:
        db.close()
        return jsonify({'error': 'Email already exists'}), 400
    
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    db.create_user(email, hashed_password.decode('utf-8'))
    user = db.get_user_by_email(email)
    db.close()
    
    token = generate_token(user['id'])
    return jsonify({'token': token, 'user': {'email': email}})

@app.route('/api/login', methods=['POST'])
def login():
    """Log in a user with email and password."""
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({'error': 'Email and password are required'}), 400
    
    db = Database()
    user = db.get_user_by_email(email)
    db.close()
    
    if not user or not bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    token = generate_token(user['id'])
    return jsonify({'token': token, 'user': {'email': email}})

@app.route('/api/google-login', methods=['POST'])
def google_login():
    """Handle Google OAuth login."""
    data = request.json
    token = data.get('token')
    
    if not token:
        return jsonify({'error': 'Token is required'}), 400
    
    try:
        idinfo = id_token.verify_oauth2_token(
            token,
            Request(),
            app.config['GOOGLE_CLIENT_ID']
        )
        email = idinfo['email']
        google_id = idinfo['sub']
        
        db = Database()
        user = db.get_user_by_email(email)
        
        if not user:
            db.create_user(email, '', google_id)
            user = db.get_user_by_email(email)
        
        db.close()
        
        token = generate_token(user['id'])
        return jsonify({'token': token, 'user': {'email': email}})
    except ValueError as e:
        print(f"Google login error: {e}")
        return jsonify({'error': 'Invalid Google token'}), 401

@app.route('/api/scrape', methods=['POST'])
def scrape():
    """Scrape Google search results based on query."""
    data = request.json
    query = data.get('query')
    num_results = data.get('num_results', 50)
    max_pages = data.get('max_pages', 5)
    
    if not query:
        return jsonify({'error': 'Query is required'}), 400
    
    try:
        results = scrape_google_links(query, num_results, max_pages)
        if not results:
            return jsonify({
                'error': 'No results scraped. Check scraper_log.txt and chromedriver.log for details.'
            }), 400
        return jsonify({
            'message': f'Saved {len(results)} results to scrapped_data.csv',
            'results_count': len(results),
            'results': results
        })
    except Exception as e:
        logging.error(f"Scrape endpoint error: {str(e)}")
        return jsonify({
            'error': f'Scraping failed: {str(e)}. Check scraper_log.txt and chromedriver.log.'
        }), 500

@app.route('/api/process', methods=['POST'])
def process():
    """Process scraped data through email validation, segmentation, and scoring."""
    input_file = os.path.join('data', 'scrapped_data.csv')
    cleaned_file = os.path.join('data', 'cleaned_data.csv')
    segmented_file = os.path.join('data', 'segmented_data.csv')
    scored_file = os.path.join('data', 'scored_data.csv')
    
    if not os.path.exists(input_file):
        return jsonify({'error': 'No scraped data available. Run scrape first.'}), 400
    
    try:
        with open(input_file, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            header = next(reader, None)
            if not header:
                return jsonify({'error': 'Scrapped data CSV is empty or invalid.'}), 400
            first_row = next(reader, None)
            if not first_row:
                return jsonify({'error': 'Scrapped data CSV contains no data rows.'}), 400
    except Exception as e:
        return jsonify({'error': f'Error reading scrapped data CSV: {str(e)}'}), 400
    
    try:
        filter_deliverable_emails(input_file, cleaned_file)
        add_name_and_location_columns(cleaned_file, segmented_file)
        score_data(segmented_file, scored_file)
        return jsonify({'message': 'Processing completed', 'file': scored_file})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Processing error: {str(e)}'}), 500

@app.route('/api/download', methods=['GET'])
def download():
    """Download the scored data CSV."""
    file_path = os.path.join('data', 'scored_data.csv')
    if not os.path.exists(file_path):
        return jsonify({'error': 'No scored data available'}), 404
    
    with open(file_path, 'r', encoding='utf-8') as f:
        data = f.read()
    return jsonify({'data': data})

@app.route('/api/reset', methods=['POST'])
def reset():
    """Reset all CSV files."""
    files = [
        os.path.join('data', 'scrapped_data.csv'),
        os.path.join('data', 'cleaned_data.csv'),
        os.path.join('data', 'segmented_data.csv'),
        os.path.join('data', 'scored_data.csv')
    ]
    for file in files:
        if os.path.exists(file):
            os.remove(file)
    return jsonify({'message': 'CSV files reset'})

@app.route('/api/email', methods=['POST'])
def email():
    """Send emails based on scored data."""
    data = request.json
    config = {
        'sender_email': data.get('sender_email'),
        'sender_password': data.get('sender_password'),
        'company_name': data.get('company_name'),
        'company_address': data.get('company_address'),
        'unsubscribe_link': data.get('unsubscribe_link')
    }
    
    if not all([config['sender_email'], config['sender_password'], config['company_name']]):
        return jsonify({'error': 'Missing required email configuration'}), 400
    
    try:
        send_emails(os.path.join('data', 'scored_data.csv'), config)
        return jsonify({'message': 'Emails sent'})
    except Exception as e:
        return jsonify({'error': f'Email sending failed: {str(e)}'}), 500

if __name__ == '__main__':
    os.makedirs('data', exist_ok=True)
    app.run(debug=True, port=5000) 