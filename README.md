# AI Logo Generator

StyleGAN2-based AI logo generation with Flask web interface.

## Current Status

⚠️ **Model Files Available on Request:**
- For privacy and security purposes, trained model files are not included in this repository
- Contact: **ragavan.ramasamy.per@gmail.com** to request model files
- Required files: `sty_0.h5`, `sty.json`, `styMA_0.h5`, `styMA.json`

## Generated Logos Showcase

The system has successfully generated **50 unique logos** demonstrating the power of StyleGAN2 for logo creation. These samples showcase:

### **Sample Outputs**

<div align="center">

![Logo 1](showcase/1.PNG) ![Logo 2](showcase/2.PNG) ![Logo 3](showcase/3.PNG) ![Logo 4](showcase/4.PNG) ![Logo 5](showcase/5.PNG)

![Logo 6](showcase/6.PNG) ![Logo 7](showcase/7.PNG) ![Logo 8](showcase/8.PNG) ![Logo 9](showcase/9.PNG) ![Logo 10](showcase/10.PNG)

![Logo 11](showcase/11.PNG) ![Logo 12](showcase/12.PNG) ![Logo 13](showcase/13.PNG) ![Logo 14](showcase/14.PNG) ![Logo 15](showcase/15.PNG)

</div>

### **Key Features Demonstrated:**

- **Pattern Variations**: Different geometric and abstract patterns
- **Color Schemes**: Various color combinations and palettes  
- **Style Consistency**: Maintained brand identity across variations
- **Quality**: High-resolution 64x64 pixel logos
- **Diversity**: 50 unique designs showcasing model capabilities

*All logos are stored in the `showcase/` directory for reference.*

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set environment variables:
```bash
export SECRET_KEY=your-secret-key
export AUTH_SERVICE_URL=http://your-auth-service.com/services/checkAccessibility
export LOG_LEVEL=INFO
export MODEL_VERSION=0
```

3. **Request Model Files:**
   - Email: **ragavan.ramasamy.per@gmail.com**
   - Subject: "AI Logo Generator Model Files Request"
   - Include your use case and organization details

4. Place received model files in `static/Models/`:
   - ✅ **Available**: `dis_0.h5`, `dis.json`, `gen_0.h5`, `gen.json`, `genMA_0.h5`, `genMA.json`
   - 📧 **Request Required**: `sty_0.h5`, `sty.json`, `styMA_0.h5`, `styMA.json`

5. Run the application:
```bash
python app_production.py
```

## Usage

### Web Interface
- Visit `http://localhost:5000` for the web interface
- Use form controls to generate logos

### API
- Endpoint: `POST /api`
- Headers required: `Authorization`, `AiServiceKey`, `emailId`
- Returns base64-encoded images

### Health Check
- Endpoint: `GET /health`
- Returns service status

## Production

For production deployment:
- Use Gunicorn: `gunicorn --bind 0.0.0.0:5000 app_production:app`
- Set proper environment variables
- Use reverse proxy (nginx) for HTTPS
- Monitor logs in `logs/app.log`

## Privacy & Security

- Model files are not distributed publicly for security reasons
- Generated logos are stored in user-specific directories
- Authentication required for API access
- All requests are logged for monitoring

## Contributing

We welcome contributions to improve the AI Logo Generator! Here's how you can help:

### **How to Contribute:**

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Make your changes** and test thoroughly
4. **Commit your changes**: `git commit -m 'Add amazing feature'`
5. **Push to the branch**: `git push origin feature/amazing-feature`
6. **Open a Pull Request**

### **Areas for Contribution:**

- **Model Improvements**: Enhance StyleGAN2 implementation
- **UI/UX**: Improve web interface design and user experience
- **API Features**: Add new endpoints or functionality
- **Documentation**: Improve code comments and documentation
- **Testing**: Add unit tests and integration tests
- **Performance**: Optimize model loading and generation speed
- **Security**: Enhance authentication and validation

### **Code Style:**

- Follow PEP 8 Python style guidelines
- Add docstrings to new functions
- Include type hints where appropriate
- Write clear commit messages

### **Questions?**

If you have questions about contributing, feel free to:
- Open an issue for discussion
- Contact: **ragavan.ramasamy.per@gmail.com**

## Author

**Ragavan Ramasamy**
- GitHub: [@ragavanRam98](https://github.com/ragavanRam98)
- Email: ragavan.ramasamy.per@gmail.com

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
