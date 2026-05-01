from datetime import datetime
from app import db

class Clothing(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    color = db.Column(db.String(50), nullable=False)
    style = db.Column(db.String(50), default='休闲')
    season = db.Column(db.String(20), default='四季')
    occasion = db.Column(db.String(50), default='日常')
    image_path = db.Column(db.String(200))
    is_favorite = db.Column(db.Boolean, default=False)
    is_used = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    CLOTHING_TYPES = [
        'T恤', '衬衫', '卫衣', '毛衣', '外套', '夹克', '西装',
        '裤子', '牛仔裤', '短裤', '裙子', '连衣裙',
        '鞋子', '靴子', '运动鞋',
        '围巾', '帽子', '包包', '配饰'
    ]
    
    COLORS = [
        '白色', '黑色', '灰色', '米色',
        '红色', '粉色', '橙色', '黄色',
        '绿色', '青色', '蓝色', '紫色',
        '棕色', '卡其色', '驼色', '金色', '银色'
    ]
    
    STYLES = [
        '休闲', '商务', '运动', '优雅', '复古', '街头', '文艺'
    ]
    
    SEASONS = [
        '春季', '夏季', '秋季', '冬季', '四季'
    ]
    
    OCCASIONS = [
        '日常', '工作', '约会', '运动', '聚会', '旅行', '正式场合'
    ]
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'color': self.color,
            'style': self.style,
            'season': self.season,
            'occasion': self.occasion,
            'image_path': self.image_path,
            'is_favorite': self.is_favorite,
            'is_used': self.is_used
        }

class OutfitCalendar(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, unique=True)
    description = db.Column(db.Text)
    clothes_ids = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'date': self.date.isoformat(),
            'description': self.description,
            'clothes_ids': self.clothes_ids
        }
