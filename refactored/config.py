import os
from datetime import timedelta
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field


@dataclass
class Config:
    SECRET_KEY: str = os.environ.get('SECRET_KEY', 'smart-wardrobe-default-secret-key-change-in-production')
    SQLALCHEMY_DATABASE_URI: str = os.environ.get('DATABASE_URL', 'sqlite:///wardrobe.db')
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    SQLALCHEMY_ECHO: bool = os.environ.get('SQLALCHEMY_ECHO', 'False').lower() == 'true'
    
    UPLOAD_FOLDER: str = os.environ.get('UPLOAD_FOLDER', 'static/uploads')
    MAX_CONTENT_LENGTH: int = 16 * 1024 * 1024
    ALLOWED_EXTENSIONS: set = field(default_factory=lambda: {'png', 'jpg', 'jpeg', 'gif'})
    
    WEATHER_API_KEY: Optional[str] = os.environ.get('WEATHER_API_KEY')
    DEFAULT_CITY: str = os.environ.get('DEFAULT_CITY', 'Beijing')
    
    DEBUG: bool = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    HOST: str = os.environ.get('HOST', '0.0.0.0')
    PORT: int = int(os.environ.get('PORT', 5000))
    
    PERMANENT_SESSION_LIFETIME: timedelta = timedelta(days=31)
    SESSION_COOKIE_SECURE: bool = not DEBUG
    SESSION_COOKIE_HTTPONLY: bool = True
    
    LOG_LEVEL: str = os.environ.get('LOG_LEVEL', 'INFO' if not DEBUG else 'DEBUG')
    
    CLOTHING_TYPES: List[str] = field(default_factory=lambda: [
        'T恤', '衬衫', '卫衣', '毛衣', '外套', '夹克', '西装',
        '裤子', '牛仔裤', '短裤', '裙子', '连衣裙',
        '鞋子', '靴子', '运动鞋',
        '围巾', '帽子', '包包', '配饰'
    ])
    
    COLORS: List[str] = field(default_factory=lambda: [
        '白色', '黑色', '灰色', '米色',
        '红色', '粉色', '橙色', '黄色',
        '绿色', '青色', '蓝色', '紫色',
        '棕色', '卡其色', '驼色', '金色', '银色'
    ])
    
    STYLES: List[str] = field(default_factory=lambda: [
        '休闲', '商务', '运动', '优雅', '复古', '街头', '文艺'
    ])
    
    SEASONS: List[str] = field(default_factory=lambda: [
        '春季', '夏季', '秋季', '冬季', '四季'
    ])
    
    OCCASIONS: List[str] = field(default_factory=lambda: [
        '日常', '工作', '约会', '运动', '聚会', '旅行', '正式场合'
    ])
    
    @property
    def basedir(self) -> str:
        return os.path.abspath(os.path.dirname(__file__))
    
    def get_absolute_upload_folder(self) -> str:
        return os.path.join(self.basedir, self.UPLOAD_FOLDER)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'SECRET_KEY': self.SECRET_KEY,
            'SQLALCHEMY_DATABASE_URI': self.SQLALCHEMY_DATABASE_URI,
            'SQLALCHEMY_TRACK_MODIFICATIONS': self.SQLALCHEMY_TRACK_MODIFICATIONS,
            'SQLALCHEMY_ECHO': self.SQLALCHEMY_ECHO,
            'UPLOAD_FOLDER': self.UPLOAD_FOLDER,
            'MAX_CONTENT_LENGTH': self.MAX_CONTENT_LENGTH,
            'ALLOWED_EXTENSIONS': self.ALLOWED_EXTENSIONS,
            'WEATHER_API_KEY': self.WEATHER_API_KEY,
            'DEFAULT_CITY': self.DEFAULT_CITY,
            'DEBUG': self.DEBUG,
            'HOST': self.HOST,
            'PORT': self.PORT,
        }


class DevelopmentConfig(Config):
    DEBUG: bool = True
    SQLALCHEMY_ECHO: bool = True


class ProductionConfig(Config):
    DEBUG: bool = False
    SQLALCHEMY_ECHO: bool = False
    SESSION_COOKIE_SECURE: bool = True
    
    def __init__(self):
        super().__init__()
        if not os.environ.get('SECRET_KEY'):
            raise ValueError('SECRET_KEY must be set in production environment')


class TestingConfig(Config):
    TESTING: bool = True
    SQLALCHEMY_DATABASE_URI: str = 'sqlite:///:memory:'


config_by_name: Dict[str, type] = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
}


def get_config(config_name: Optional[str] = None) -> Config:
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    config_class = config_by_name.get(config_name, DevelopmentConfig)
    return config_class()
