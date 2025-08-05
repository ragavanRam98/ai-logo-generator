import os
from pathlib import Path

class Config:
    BASE_DIR = Path(__file__).parent.absolute()
    
    SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    HOST = os.environ.get('FLASK_HOST', '0.0.0.0')
    PORT = int(os.environ.get('FLASK_PORT', 5000))
    
    IMG_SIZE = 64
    LATENT_SIZE = 64
    N_IMAGES = 4
    LABEL_SIZE = 4
    
    STATIC_DIR = BASE_DIR / 'static'
    MODELS_DIR = STATIC_DIR / 'Models'
    IMAGES_DIR = STATIC_DIR / 'image'
    DATA_DIR = BASE_DIR / 'data'
    LOGS_DIR = BASE_DIR / 'logs'
    
    AUTH_SERVICE_URL = os.environ.get('AUTH_SERVICE_URL', 'http://localhost:3000/services/checkAccessibility')
    
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = LOGS_DIR / 'app.log'
    
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    
    MODEL_VERSION = int(os.environ.get('MODEL_VERSION', 0))
    
    @classmethod
    def ensure_directories(cls):
        directories = [
            cls.STATIC_DIR,
            cls.MODELS_DIR,
            cls.IMAGES_DIR,
            cls.DATA_DIR,
            cls.LOGS_DIR
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            
        user_dirs = [
            cls.IMAGES_DIR / 'logo' / 'color',
            cls.IMAGES_DIR / 'logo' / 'pattern'
        ]
        
        for directory in user_dirs:
            directory.mkdir(parents=True, exist_ok=True) 