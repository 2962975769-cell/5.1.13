from datetime import datetime
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict

from app import db
from app.utils.exceptions import NotFoundException


class Clothing(db.Model):
    __tablename__ = 'clothing'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    type = db.Column(db.String(50), nullable=False, index=True)
    color = db.Column(db.String(50), nullable=False, index=True)
    style = db.Column(db.String(50), default='休闲', index=True)
    season = db.Column(db.String(20), default='四季', index=True)
    occasion = db.Column(db.String(50), default='日常', index=True)
    image_path = db.Column(db.String(200), nullable=True)
    is_favorite = db.Column(db.Boolean, default=False, index=True)
    is_used = db.Column(db.Boolean, default=True, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    CLOTHING_TYPES: List[str] = [
        'T恤', '衬衫', '卫衣', '毛衣', '外套', '夹克', '西装',
        '裤子', '牛仔裤', '短裤', '裙子', '连衣裙',
        '鞋子', '靴子', '运动鞋',
        '围巾', '帽子', '包包', '配饰'
    ]
    
    COLORS: List[str] = [
        '白色', '黑色', '灰色', '米色',
        '红色', '粉色', '橙色', '黄色',
        '绿色', '青色', '蓝色', '紫色',
        '棕色', '卡其色', '驼色', '金色', '银色'
    ]
    
    STYLES: List[str] = [
        '休闲', '商务', '运动', '优雅', '复古', '街头', '文艺'
    ]
    
    SEASONS: List[str] = [
        '春季', '夏季', '秋季', '冬季', '四季'
    ]
    
    OCCASIONS: List[str] = [
        '日常', '工作', '约会', '运动', '聚会', '旅行', '正式场合'
    ]
    
    def to_dict(self) -> Dict[str, Any]:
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
            'is_used': self.is_used,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
    
    @classmethod
    def get_by_id(cls, clothing_id: int) -> 'Clothing':
        clothing = cls.query.get(clothing_id)
        if not clothing:
            raise NotFoundException(message=f'Clothing with id {clothing_id} not found')
        return clothing
    
    @classmethod
    def get_all(cls, include_unused: bool = False) -> List['Clothing']:
        query = cls.query
        if not include_unused:
            query = query.filter_by(is_used=True)
        return query.order_by(cls.created_at.desc()).all()
    
    @classmethod
    def get_favorites(cls) -> List['Clothing']:
        return cls.query.filter_by(is_favorite=True, is_used=True).order_by(cls.created_at.desc()).all()
    
    @classmethod
    def get_by_type(cls, clothing_type: str) -> List['Clothing']:
        return cls.query.filter_by(type=clothing_type, is_used=True).all()
    
    @classmethod
    def get_by_color(cls, color: str) -> List['Clothing']:
        return cls.query.filter_by(color=color, is_used=True).all()
    
    @classmethod
    def get_by_style(cls, style: str) -> List['Clothing']:
        return cls.query.filter_by(style=style, is_used=True).all()
    
    @classmethod
    def get_by_occasion(cls, occasion: str) -> List['Clothing']:
        return cls.query.filter_by(occasion=occasion, is_used=True).all()
    
    @classmethod
    def count(cls, include_unused: bool = False) -> int:
        query = cls.query
        if not include_unused:
            query = query.filter_by(is_used=True)
        return query.count()
    
    @classmethod
    def count_by_type(cls) -> List[tuple]:
        from sqlalchemy import func
        return db.session.query(
            cls.type, func.count(cls.id)
        ).filter_by(is_used=True).group_by(cls.type).all()
    
    @classmethod
    def count_by_color(cls) -> List[tuple]:
        from sqlalchemy import func
        return db.session.query(
            cls.color, func.count(cls.id)
        ).filter_by(is_used=True).group_by(cls.color).all()
    
    @classmethod
    def count_by_style(cls) -> List[tuple]:
        from sqlalchemy import func
        return db.session.query(
            cls.style, func.count(cls.id)
        ).filter_by(is_used=True).group_by(cls.style).all()
    
    @classmethod
    def count_favorites(cls) -> int:
        return cls.query.filter_by(is_favorite=True, is_used=True).count()
    
    @classmethod
    def count_used(cls) -> int:
        return cls.query.filter_by(is_used=True).count()
    
    @classmethod
    def count_unused(cls) -> int:
        return cls.query.filter_by(is_used=False).count()
    
    def save(self) -> None:
        try:
            db.session.add(self)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            from app.utils.exceptions import DatabaseException
            raise DatabaseException(message=f'Failed to save clothing: {str(e)}')
    
    def delete(self) -> None:
        try:
            db.session.delete(self)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            from app.utils.exceptions import DatabaseException
            raise DatabaseException(message=f'Failed to delete clothing: {str(e)}')
    
    def __repr__(self) -> str:
        return f'<Clothing {self.id}: {self.name} ({self.type})>'


class OutfitCalendar(db.Model):
    __tablename__ = 'outfit_calendar'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    date = db.Column(db.Date, nullable=False, unique=True, index=True)
    description = db.Column(db.Text, nullable=True)
    clothes_ids = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'date': self.date.isoformat() if self.date else None,
            'description': self.description,
            'clothes_ids': self.clothes_ids,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
    
    @classmethod
    def get_by_id(cls, calendar_id: int) -> 'OutfitCalendar':
        calendar = cls.query.get(calendar_id)
        if not calendar:
            raise NotFoundException(message=f'OutfitCalendar with id {calendar_id} not found')
        return calendar
    
    @classmethod
    def get_by_date(cls, outfit_date) -> Optional['OutfitCalendar']:
        return cls.query.filter_by(date=outfit_date).first()
    
    @classmethod
    def get_by_date_range(cls, start_date, end_date) -> List['OutfitCalendar']:
        return cls.query.filter(
            cls.date >= start_date,
            cls.date <= end_date
        ).all()
    
    def get_clothes(self) -> List[Clothing]:
        if not self.clothes_ids:
            return []
        
        try:
            clothes_ids = [int(cid) for cid in self.clothes_ids.split(',') if cid.strip()]
            if not clothes_ids:
                return []
            
            return Clothing.query.filter(Clothing.id.in_(clothes_ids)).all()
        except ValueError:
            return []
    
    def save(self) -> None:
        try:
            db.session.add(self)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            from app.utils.exceptions import DatabaseException
            raise DatabaseException(message=f'Failed to save outfit calendar: {str(e)}')
    
    def delete(self) -> None:
        try:
            db.session.delete(self)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            from app.utils.exceptions import DatabaseException
            raise DatabaseException(message=f'Failed to delete outfit calendar: {str(e)}')
    
    def __repr__(self) -> str:
        return f'<OutfitCalendar {self.id}: {self.date}>'
