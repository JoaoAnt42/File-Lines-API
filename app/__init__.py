from flask import Flask, g, render_template
import os

from app.services import FileService


def create_app(config_name=None):
    app = Flask(__name__)

    if config_name == 'testing':
        from app.config import TestingConfig
        app.config.from_object(TestingConfig)
    else:
        from app.config import Config
        app.config.from_object(Config)

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    @app.before_request
    def init_file_service():
        g.file_service = FileService(
            app.config['UPLOAD_FOLDER'],
            app.config['ALLOWED_EXTENSIONS']
        )

    from app.api import api_bp
    app.register_blueprint(api_bp, url_prefix='/api/v1')

    @app.get('/health')
    def health():
        return {'status': 'ok'}

    @app.get('/')
    def index():
        return render_template('index.html')

    register_error_handlers(app)

    return app


def register_error_handlers(app):
    @app.errorhandler(FileNotFoundError)
    def handle_not_found(e):
        return {'error': str(e)}, 404

    @app.errorhandler(ValueError)
    def handle_bad_request(e):
        return {'error': str(e)}, 400

    @app.errorhandler(413)
    def handle_too_large(e):
        return {'error': 'File too large'}, 413
