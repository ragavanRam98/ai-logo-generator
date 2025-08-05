import logging
import os
import re
import string
import random
from pathlib import Path
from typing import Optional, Dict, Any
from flask import request, jsonify
import requests
from config import Config

def setup_logging():
    logging.basicConfig(
        level=getattr(logging, Config.LOG_LEVEL),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(Config.LOG_FILE),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logging()

def validate_email(email: str) -> bool:
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_api_key(api_key: str) -> bool:
    return len(api_key) >= 8 and api_key.isalnum()

def sanitize_filename(filename: str) -> str:
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    if len(filename) > 100:
        filename = filename[:100]
    return filename

def generate_random_filename(extension: str = '.jpg') -> str:
    N = 7
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=N)) + extension

def create_user_directories(username: str) -> Dict[str, Path]:
    if not username:
        raise ValueError("Username cannot be empty")
    
    username = sanitize_filename(username)
    user_dir = Config.IMAGES_DIR / username
    logo_dir = user_dir / 'logo'
    color_dir = logo_dir / 'color'
    pattern_dir = logo_dir / 'pattern'
    
    for directory in [user_dir, logo_dir, color_dir, pattern_dir]:
        directory.mkdir(parents=True, exist_ok=True)
    
    return {
        'user_dir': user_dir,
        'logo_dir': logo_dir,
        'color_dir': color_dir,
        'pattern_dir': pattern_dir
    }

def validate_request_headers(headers) -> Dict[str, str]:
    required_headers = ['Authorization', 'AiServiceKey', 'emailId']
    missing_headers = [header for header in required_headers if header not in headers]
    
    if missing_headers:
        raise ValueError(f"Missing required headers: {missing_headers}")
    
    email_id = headers['emailId']
    if not validate_email(email_id):
        raise ValueError("Invalid email format")
    
    api_key = headers['AiServiceKey']
    if not validate_api_key(api_key):
        raise ValueError("Invalid API key format")
    
    return {
        'authorization': headers['Authorization'],
        'api_key': api_key,
        'email_id': email_id
    }

def check_authentication(auth_token: str, service_key: str, email_id: str) -> bool:
    try:
        payload = {
            "emailId": email_id,
            "apiKey": service_key
        }
        
        headers = {
            'Authorization': auth_token,
            'apiKey': service_key,
            'Content-Type': 'application/json'
        }
        
        response = requests.post(
            Config.AUTH_SERVICE_URL,
            headers=headers,
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            return "You Api key is valid" in response.text
        else:
            logger.warning(f"Auth service returned status {response.status_code}")
            return False
            
    except requests.RequestException as e:
        logger.error(f"Auth service error: {e}")
        return False
    except Exception as e:
        logger.error(f"Unexpected auth error: {e}")
        return False

def validate_generation_params(params: Dict[str, Any]) -> Dict[str, Any]:
    validated = {}
    
    label = params.get('label', 0)
    try:
        label = int(label)
        if not 0 <= label < Config.LABEL_SIZE:
            raise ValueError(f"Label must be between 0 and {Config.LABEL_SIZE - 1}")
        validated['label'] = label
    except (ValueError, TypeError):
        raise ValueError("Invalid label parameter")
    
    noise = params.get('noise', 0.5)
    try:
        noise = float(noise)
        if not 0.0 <= noise <= 1.0:
            raise ValueError("Noise must be between 0.0 and 1.0")
        validated['noise'] = noise
    except (ValueError, TypeError):
        raise ValueError("Invalid noise parameter")
    
    pattern = params.get('pattern')
    if pattern is not None:
        if pattern in ['rand', 'autre']:
            validated['pattern'] = pattern
        else:
            try:
                pattern_idx = int(pattern)
                if not 0 <= pattern_idx < Config.N_IMAGES:
                    raise ValueError(f"Pattern index must be between 0 and {Config.N_IMAGES - 1}")
                validated['pattern'] = pattern_idx
            except (ValueError, TypeError):
                raise ValueError("Invalid pattern parameter")
    
    color = params.get('color')
    if color is not None:
        if color in ['rand', 'autre']:
            validated['color'] = color
        else:
            try:
                color_idx = int(color)
                if not 0 <= color_idx < Config.N_IMAGES:
                    raise ValueError(f"Color index must be between 0 and {Config.N_IMAGES - 1}")
                validated['color'] = color_idx
            except (ValueError, TypeError):
                raise ValueError("Invalid color parameter")
    
    return validated

def handle_error(error: Exception, status_code: int = 500) -> tuple:
    error_message = str(error)
    logger.error(f"Error occurred: {error_message}")
    
    return jsonify({
        'error': error_message,
        'status': 'error'
    }), status_code

def log_request_info():
    logger.info(f"Request: {request.method} {request.path}")
    logger.info(f"Headers: {dict(request.headers)}")
    if request.json:
        logger.info(f"JSON data: {request.json}")
    if request.form:
        logger.info(f"Form data: {dict(request.form)}") 

def validate_model_files():
    """Check if required model files exist."""
    required_files = [
        "dis_0.h5", "dis.json",
        "gen_0.h5", "gen.json", 
        "genMA_0.h5", "genMA.json"
    ]
    
    # Optional style files (may not be available initially)
    optional_files = [
        "sty_0.h5", "sty.json",
        "styMA_0.h5", "styMA.json"
    ]
    
    missing_required = []
    missing_optional = []
    
    for file in required_files:
        if not (Config.MODELS_DIR / file).exists():
            missing_required.append(file)
    
    for file in optional_files:
        if not (Config.MODELS_DIR / file).exists():
            missing_optional.append(file)
    
    if missing_required:
        raise FileNotFoundError(f"Missing required model files: {missing_required}")
    
    if missing_optional:
        logger.warning(f"Missing optional style files: {missing_optional}")
        logger.warning("Contact ragavan.ramasamy.per@gmail.com to request style model files")
    
    return True 