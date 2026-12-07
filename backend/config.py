import os

class Config:
    # Secret key for JWT token generation, loaded from .env
    # Fallback to 'your-secret-key' if not set in .env
    SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key')
    
    # MySQL database connection settings
    MYSQL_HOST = 'localhost'
    MYSQL_USER = 'root'
    MYSQL_PASSWORD = ''  # Your phpMyAdmin password
    MYSQL_DB = 'scraping_app'
    MYSQL_CURSORCLASS = 'DictCursor'
    
    # Google OAuth Client ID for verifying Google login tokens, loaded from .env
    # Fallback to a placeholder if not set in .env
    GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID', '639262976659-da0q2fpvm5prtkh5bvcesk8srhm0tsa9.apps.googleusercontent.com')