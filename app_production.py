import os
import numpy as np
import tensorflow as tf
from flask import Flask, request, render_template, jsonify
from flask_cors import CORS
import requests
import json
import string
import random
from pathlib import Path
import logging

from config import Config
from utils import (
    logger, validate_request_headers, check_authentication,
    validate_generation_params, handle_error, log_request_info,
    create_user_directories, generate_random_filename, validate_model_files
)
from model.stylegan_two import StyleGAN

app = Flask(__name__)
app.config.from_object(Config)

CORS(app)
app.config['CORS_HEADERS'] = 'Content-Type'
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

Config.ensure_directories()

predictor = None
base_latent = None
latents = None
base_style = None
styles = None

def initialize_model():
    global predictor, base_latent, latents, base_style, styles
    
    try:
        logger.info("Validating model files...")
        validate_model_files()
        
        logger.info("Loading StyleGAN model...")
        predictor = StyleGAN()
        predictor.load(Config.MODEL_VERSION)
        
        base_latent = np.random.normal(size=(1, Config.LATENT_SIZE))
        latents = np.random.normal(
            loc=base_latent, 
            scale=0.2, 
            size=(Config.N_IMAGES, 1, Config.LATENT_SIZE)
        )
        
        base_style = np.random.normal(size=(1, Config.LATENT_SIZE))
        styles = np.random.normal(
            loc=base_style, 
            scale=0.5, 
            size=(Config.N_IMAGES, 1, Config.LATENT_SIZE)
        )
        
        logger.info("Model loaded successfully")
        
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        raise

@app.before_first_request
def setup_app():
    try:
        initialize_model()
    except Exception as e:
        logger.error(f"Setup failed: {e}")
        raise

@app.before_request
def before_request():
    log_request_info()

@app.errorhandler(404)
def not_found(error):
    return handle_error(Exception("Endpoint not found"), 404)

@app.errorhandler(500)
def internal_error(error):
    return handle_error(Exception("Internal server error"), 500)

@app.route('/health', methods=['GET'])
def health_check():
    try:
        if predictor is None:
            return jsonify({
                'status': 'unhealthy',
                'message': 'Model not loaded'
            }), 503
        
        required_dirs = [
            Config.STATIC_DIR,
            Config.MODELS_DIR,
            Config.IMAGES_DIR
        ]
        
        for directory in required_dirs:
            if not directory.exists():
                return jsonify({
                    'status': 'unhealthy',
                    'message': f'Directory missing: {directory}'
                }), 503
        
        return jsonify({
            'status': 'healthy',
            'message': 'AI Logo Generator service running',
            'model_loaded': predictor is not None,
            'directories_ok': all(d.exists() for d in required_dirs)
        }), 200
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return handle_error(e, 500)

@app.route('/', methods=['POST', 'GET'])
def index():
    global latents, styles, base_latent, base_style
    
    try:
        resp_values = {
            "pattern": "",
            "color": "",
            "label": 0,
            "noise": 0.5,
            "generatedImage": "",
            "ImagePatterns": [],
            "ImageColors": []
        }
        
        if request.method == 'POST':
            values = request.form
            resp_values['pattern'] = values.get("pattern", "")
            resp_values['color'] = values.get("color", "")
            
            if values.get("pattern") is not None:
                if values.get("pattern") == "rand":
                    latents = np.random.normal(size=(Config.N_IMAGES, 1, Config.LATENT_SIZE))
                elif values.get("pattern") == "autre":
                    latents = np.random.normal(
                        loc=base_latent, 
                        scale=0.2, 
                        size=(Config.N_IMAGES, 1, Config.LATENT_SIZE)
                    )
                elif int(values.get("pattern")) in range(Config.N_IMAGES):
                    base_latent = latents[int(values.get("pattern"))]
                    latents = np.random.normal(
                        loc=base_latent, 
                        scale=0.2, 
                        size=(Config.N_IMAGES, 1, Config.LATENT_SIZE)
                    )
            
            elif values.get("color") is not None:
                if values.get("color") == "rand":
                    styles = np.random.normal(size=(Config.N_IMAGES, 1, Config.LATENT_SIZE))
                elif values.get("color") == "autre":
                    styles = np.random.normal(
                        loc=base_latent, 
                        scale=0.5, 
                        size=(Config.N_IMAGES, 1, Config.LATENT_SIZE)
                    )
                elif int(values.get("color")) in range(Config.N_IMAGES):
                    base_style = styles[int(values.get("color"))]
                    styles = np.random.normal(
                        loc=base_style, 
                        scale=0.5, 
                        size=(Config.N_IMAGES, 1, Config.LATENT_SIZE)
                    )
        else:
            values = {"label": 0, "noise": 0.5}
        
        validated_params = validate_generation_params(values)
        label = validated_params['label']
        noise = validated_params['noise']
        
        resp_values['label'] = label
        resp_values['noise'] = noise
        
        pattern = []
        colors = []
        
        resp_values["generatedImage"] = predictor.generateImage(
            base_latent, 
            label,
            np.ones((1, Config.IMG_SIZE, Config.IMG_SIZE, 1)) * noise,
            base_style,
            "static/image/image.jpg"
        )
        
        for i in range(latents.shape[0]):
            pattern.append(predictor.generateImage(
                latents[i], 
                label,
                np.ones((1, Config.IMG_SIZE, Config.IMG_SIZE, 1)) * noise,
                base_style,
                f"static/image/logo/pattern/i{i}.jpg"
            ))
        resp_values['ImagePatterns'] = pattern
        
        for i in range(styles.shape[0]):
            colors.append(predictor.generateImage(
                base_latent, 
                label,
                np.ones((1, Config.IMG_SIZE, Config.IMG_SIZE, 1)) * noise,
                styles[i],
                f"static/image/logo/color/i{i}.jpg"
            ))
        resp_values['ImageColors'] = colors
        
        return render_template('index.html', val=resp_values)
        
    except Exception as e:
        logger.error(f"Error in index endpoint: {e}")
        return handle_error(e, 500)

@app.route('/api', methods=['POST', 'GET'])
def api():
    global latents, styles, base_latent, base_style
    
    try:
        header_data = validate_request_headers(request.headers)
        authorization = header_data['authorization']
        api_key = header_data['api_key']
        email_id = header_data['email_id']
        
        if not check_authentication(authorization, api_key, email_id):
            return jsonify({'error': 'Unauthorized access'}), 401
        
        username = email_id.split("@")[0] if email_id else ""
        user_dirs = create_user_directories(username)
        
        resp_values = {
            "pattern": "",
            "color": "",
            "label": 0,
            "noise": 0.5,
            "generatedImage": "",
            "ImagePatterns": [],
            "ImageColors": []
        }
        
        if request.method == 'POST':
            values = request.form
            resp_values['pattern'] = values.get("pattern", "")
            resp_values['color'] = values.get("color", "")
            
            if values.get("pattern") is not None:
                if values.get("pattern") == "rand":
                    latents = np.random.normal(size=(Config.N_IMAGES, 1, Config.LATENT_SIZE))
                elif values.get("pattern") == "autre":
                    latents = np.random.normal(
                        loc=base_latent, 
                        scale=0.2, 
                        size=(Config.N_IMAGES, 1, Config.LATENT_SIZE)
                    )
                elif int(values.get("pattern")) in range(Config.N_IMAGES):
                    base_latent = latents[int(values.get("pattern"))]
                    latents = np.random.normal(
                        loc=base_latent, 
                        scale=0.2, 
                        size=(Config.N_IMAGES, 1, Config.LATENT_SIZE)
                    )
            
            elif values.get("color") is not None:
                if values.get("color") == "rand":
                    styles = np.random.normal(size=(Config.N_IMAGES, 1, Config.LATENT_SIZE))
                elif values.get("color") == "autre":
                    styles = np.random.normal(
                        loc=base_latent, 
                        scale=0.5, 
                        size=(Config.N_IMAGES, 1, Config.LATENT_SIZE)
                    )
                elif int(values.get("color")) in range(Config.N_IMAGES):
                    base_style = styles[int(values.get("color"))]
                    styles = np.random.normal(
                        loc=base_style, 
                        scale=0.5, 
                        size=(Config.N_IMAGES, 1, Config.LATENT_SIZE)
                    )
        else:
            values = {"label": 0, "noise": 0.5}
        
        validated_params = validate_generation_params(values)
        label = validated_params['label']
        noise = validated_params['noise']
        
        resp_values['label'] = label
        resp_values['noise'] = noise
        
        pattern = []
        colors = []
        
        rand_img_name = generate_random_filename()
        resp_values["generatedImage"] = predictor.generateImage(
            base_latent, 
            label,
            np.ones((1, Config.IMG_SIZE, Config.IMG_SIZE, 1)) * noise,
            base_style,
            str(user_dirs['user_dir'] / rand_img_name)
        )
        
        for i in range(latents.shape[0]):
            rand_img_name = generate_random_filename()
            pattern.append(predictor.generateImage(
                latents[i], 
                label,
                np.ones((1, Config.IMG_SIZE, Config.IMG_SIZE, 1)) * noise,
                base_style,
                str(user_dirs['pattern_dir'] / rand_img_name)
            ))
        resp_values['ImagePatterns'] = pattern
        
        for i in range(styles.shape[0]):
            rand_img_name = generate_random_filename()
            colors.append(predictor.generateImage(
                base_latent, 
                label,
                np.ones((1, Config.IMG_SIZE, Config.IMG_SIZE, 1)) * noise,
                styles[i],
                str(user_dirs['color_dir'] / rand_img_name)
            ))
        resp_values['ImageColors'] = colors
        
        return jsonify(resp_values)
        
    except ValueError as e:
        logger.warning(f"Validation error: {e}")
        return handle_error(e, 400)
    except Exception as e:
        logger.error(f"Error in API endpoint: {e}")
        return handle_error(e, 500)

if __name__ == "__main__":
    try:
        logger.info("Starting AI Logo Generator...")
        app.run(
            host=Config.HOST,
            port=Config.PORT,
            debug=Config.DEBUG,
            use_reloader=False
        )
    except Exception as e:
        logger.error(f"Failed to start: {e}")
        raise 