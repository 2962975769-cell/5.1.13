from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config
import os

db = SQLAlchemy()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    from app.routes.main import main
    from app.routes.clothes import clothes
    from app.routes.recommendation import recommendation
    from app.routes.calendar import calendar
    
    app.register_blueprint(main)
    app.register_blueprint(clothes, url_prefix='/clothes')
    app.register_blueprint(recommendation, url_prefix='/recommendation')
    app.register_blueprint(calendar, url_prefix='/calendar')
    
    with app.app_context():
        db.create_all()
    
    return app
