import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')
    JWT_ACCESS_TOKEN_EXPIRES = 3600  # 1 hour
    
    # Database Configuration
    SQLALCHEMY_DATABASE_URI = 'sqlite:///weapon_detection.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Twilio Configuration
    TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
    TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
    TWILIO_PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER')
    ALERT_PHONE_NUMBER = os.getenv('ALERT_PHONE_NUMBER')
    
    # Base URL for MMS images (use ngrok URL for external access)
    BASE_URL = os.getenv('BASE_URL', '')

    # Local development location override
    LOCAL_LATITUDE = os.getenv('LOCAL_LATITUDE', '')
    LOCAL_LONGITUDE = os.getenv('LOCAL_LONGITUDE', '')
    LOCAL_LOCATION_NAME = os.getenv('LOCAL_LOCATION_NAME', '')

    # Admin Credentials
    ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'admin')
    ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'admin123')
    
    # Detection Settings
    CONFIDENCE_THRESHOLD = float(os.getenv('CONFIDENCE_THRESHOLD', 0.5))
    ALERT_COOLDOWN = int(os.getenv('ALERT_COOLDOWN', 30))
    MODEL_PATH = 'models/weapon_detector.pt'
    CONFIDENCE_THRESHOLD = 0.6
    
    # Upload Configuration
    DETECTION_FOLDER = 'static/detections'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
