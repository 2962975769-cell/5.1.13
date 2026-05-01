import os
import logging
from typing import Optional, Type
from flask import Flask, render_template, request
from flask_sqlalchemy import SQLAlchemy
from werkzeug.exceptions import HTTPException

from config import Config, get_config
from app.utils.exceptions import (
    AppException, DatabaseException, ValidationException,
    NotFoundException, UnauthorizedException, ExternalAPIException
)

db: SQLAlchemy = SQLAlchemy()


def create_app(config_class: Type[Config] = None, config_name: str = None) -> Flask:
    if config_class is None:
        config_class = get_config(config_name).__class__
    
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    
    os.makedirs(app.config.get('UPLOAD_FOLDER', 'static/uploads'), exist_ok=True)
    
    register_blueprints(app)
    
    register_error_handlers(app)
    
    configure_logging(app)
    
    with app.app_context():
        db.create_all()
        initialize_sample_data(app)
    
    return app


def register_blueprints(app: Flask) -> None:
    from app.routes.main import main
    from app.routes.clothes import clothes
    from app.routes.recommendation import recommendation
    from app.routes.calendar import calendar
    
    app.register_blueprint(main, url_prefix='/')
    app.register_blueprint(clothes, url_prefix='/clothes')
    app.register_blueprint(recommendation, url_prefix='/recommendation')
    app.register_blueprint(calendar, url_prefix='/calendar')


def register_error_handlers(app: Flask) -> None:
    
    @app.errorhandler(AppException)
    def handle_app_exception(e: AppException):
        app.logger.error(f'AppException: {e.message}', exc_info=e)
        if request.accept_mimetypes.accept_json and not request.accept_mimetypes.accept_html:
            return e.to_dict(), e.status_code
        return render_template('errors/error.html', error=e), e.status_code
    
    @app.errorhandler(HTTPException)
    def handle_http_exception(e: HTTPException):
        app.logger.warning(f'HTTPException: {e.code} - {e.name}')
        if request.accept_mimetypes.accept_json and not request.accept_mimetypes.accept_html:
            return {'error': e.name, 'message': e.description}, e.code
        return render_template('errors/error.html', 
                             error=NotFoundException(message=e.description) if e.code == 404 
                             else AppException(message=e.description, status_code=e.code)), e.code
    
    @app.errorhandler(Exception)
    def handle_unexpected_exception(e: Exception):
        app.logger.error(f'Unexpected exception: {str(e)}', exc_info=e)
        if request.accept_mimetypes.accept_json and not request.accept_mimetypes.accept_html:
            return {'error': 'Internal Server Error', 'message': 'An unexpected error occurred'}, 500
        return render_template('errors/error.html', 
                             error=AppException(message='An unexpected error occurred')), 500


def configure_logging(app: Flask) -> None:
    log_level = getattr(logging, app.config.get('LOG_LEVEL', 'INFO'))
    
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(log_level)
    
    app.logger.setLevel(log_level)
    app.logger.addHandler(console_handler)
    
    logging.getLogger('werkzeug').setLevel(log_level)
    logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO if app.config.get('SQLALCHEMY_ECHO') else logging.WARNING)
    
    app.logger.info(f'Application started with config: {app.config.get("DEBUG") and "DEBUG" or "PRODUCTION"}')


def initialize_sample_data(app: Flask) -> None:
    from app.models import Clothing
    
    try:
        if Clothing.query.count() == 0:
            sample_clothes = [
                Clothing(name='白色T恤', type='T恤', color='白色', style='休闲', season='夏季', occasion='日常', is_favorite=False, is_used=True),
                Clothing(name='蓝色牛仔裤', type='牛仔裤', color='蓝色', style='休闲', season='四季', occasion='日常', is_favorite=False, is_used=True),
                Clothing(name='黑色西装外套', type='西装', color='黑色', style='商务', season='春秋', occasion='工作', is_favorite=True, is_used=True),
                Clothing(name='白色衬衫', type='衬衫', color='白色', style='商务', season='四季', occasion='工作', is_favorite=False, is_used=True),
                Clothing(name='红色连衣裙', type='连衣裙', color='红色', style='优雅', season='夏季', occasion='约会', is_favorite=True, is_used=True),
                Clothing(name='灰色卫衣', type='卫衣', color='灰色', style='休闲', season='春秋', occasion='日常', is_favorite=False, is_used=True),
                Clothing(name='黑色运动鞋', type='运动鞋', color='黑色', style='运动', season='四季', occasion='运动', is_favorite=False, is_used=True),
                Clothing(name='卡其色休闲裤', type='裤子', color='卡其色', style='休闲', season='春秋', occasion='日常', is_favorite=False, is_used=True),
                Clothing(name='蓝色衬衫', type='衬衫', color='蓝色', style='商务', season='四季', occasion='工作', is_favorite=False, is_used=True),
                Clothing(name='黑色西装裤', type='裤子', color='黑色', style='商务', season='四季', occasion='工作', is_favorite=False, is_used=True),
            ]
            
            for clothing in sample_clothes:
                db.session.add(clothing)
            
            db.session.commit()
            app.logger.info(f'Initialized {len(sample_clothes)} sample clothing items')
    except Exception as e:
        app.logger.warning(f'Failed to initialize sample data: {str(e)}')
        db.session.rollback()
