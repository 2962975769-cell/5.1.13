import os
from datetime import datetime
from typing import Optional, List, Dict, Any
from werkzeug.utils import secure_filename
from flask import current_app

from app import db
from app.models import Clothing
from app.utils.exceptions import (
    NotFoundException, ValidationException, 
    FileUploadException, ImageProcessingException
)
from app.utils.image_recognition import recognize_clothing


class ClothingService:
    
    @staticmethod
    def get_all_clothes(include_unused: bool = False) -> List[Clothing]:
        return Clothing.get_all(include_unused=include_unused)
    
    @staticmethod
    def get_clothing_by_id(clothing_id: int) -> Clothing:
        return Clothing.get_by_id(clothing_id)
    
    @staticmethod
    def get_favorites() -> List[Clothing]:
        return Clothing.get_favorites()
    
    @staticmethod
    def get_statistics() -> Dict[str, Any]:
        return {
            'total': Clothing.count(),
            'by_type': Clothing.count_by_type(),
            'by_color': Clothing.count_by_color(),
            'by_style': Clothing.count_by_style(),
            'favorites': Clothing.count_favorites(),
            'used': Clothing.count_used(),
            'unused': Clothing.count_unused()
        }
    
    @staticmethod
    def validate_clothing_data(data: Dict[str, Any]) -> None:
        name = data.get('name')
        if not name or not name.strip():
            raise ValidationException(message='Clothing name is required')
        
        clothing_type = data.get('type')
        if not clothing_type or clothing_type not in Clothing.CLOTHING_TYPES:
            raise ValidationException(
                message=f'Invalid clothing type: {clothing_type}',
                details={'valid_types': Clothing.CLOTHING_TYPES}
            )
        
        color = data.get('color')
        if not color or color not in Clothing.COLORS:
            raise ValidationException(
                message=f'Invalid color: {color}',
                details={'valid_colors': Clothing.COLORS}
            )
        
        style = data.get('style')
        if style and style not in Clothing.STYLES:
            raise ValidationException(
                message=f'Invalid style: {style}',
                details={'valid_styles': Clothing.STYLES}
            )
        
        season = data.get('season')
        if season and season not in Clothing.SEASONS:
            raise ValidationException(
                message=f'Invalid season: {season}',
                details={'valid_seasons': Clothing.SEASONS}
            )
        
        occasion = data.get('occasion')
        if occasion and occasion not in Clothing.OCCASIONS:
            raise ValidationException(
                message=f'Invalid occasion: {occasion}',
                details={'valid_occasions': Clothing.OCCASIONS}
            )
    
    @staticmethod
    def create_clothing(data: Dict[str, Any], image_file=None) -> Clothing:
        ClothingService.validate_clothing_data(data)
        
        image_path = None
        if image_file and image_file.filename:
            image_path = ClothingService.save_image(image_file)
        
        clothing = Clothing(
            name=data.get('name'),
            type=data.get('type', 'T恤'),
            color=data.get('color', '白色'),
            style=data.get('style', '休闲'),
            season=data.get('season', '四季'),
            occasion=data.get('occasion', '日常'),
            image_path=image_path,
            is_favorite=data.get('is_favorite', False),
            is_used=data.get('is_used', True)
        )
        
        clothing.save()
        return clothing
    
    @staticmethod
    def update_clothing(clothing_id: int, data: Dict[str, Any], image_file=None) -> Clothing:
        clothing = Clothing.get_by_id(clothing_id)
        
        if image_file and image_file.filename:
            if clothing.image_path:
                ClothingService.delete_image(clothing.image_path)
            clothing.image_path = ClothingService.save_image(image_file)
        
        if 'name' in data and data['name']:
            clothing.name = data['name']
        if 'type' in data and data['type']:
            clothing.type = data['type']
        if 'color' in data and data['color']:
            clothing.color = data['color']
        if 'style' in data and data['style']:
            clothing.style = data['style']
        if 'season' in data and data['season']:
            clothing.season = data['season']
        if 'occasion' in data and data['occasion']:
            clothing.occasion = data['occasion']
        if 'is_favorite' in data:
            clothing.is_favorite = bool(data['is_favorite'])
        if 'is_used' in data:
            clothing.is_used = bool(data['is_used'])
        
        ClothingService.validate_clothing_data({
            'name': clothing.name,
            'type': clothing.type,
            'color': clothing.color,
            'style': clothing.style,
            'season': clothing.season,
            'occasion': clothing.occasion
        })
        
        clothing.save()
        return clothing
    
    @staticmethod
    def delete_clothing(clothing_id: int) -> None:
        clothing = Clothing.get_by_id(clothing_id)
        
        if clothing.image_path:
            ClothingService.delete_image(clothing.image_path)
        
        clothing.delete()
    
    @staticmethod
    def toggle_favorite(clothing_id: int) -> Clothing:
        clothing = Clothing.get_by_id(clothing_id)
        clothing.is_favorite = not clothing.is_favorite
        clothing.save()
        return clothing
    
    @staticmethod
    def save_image(image_file) -> str:
        upload_folder = current_app.config.get('UPLOAD_FOLDER', 'static/uploads')
        allowed_extensions = current_app.config.get('ALLOWED_EXTENSIONS', {'png', 'jpg', 'jpeg', 'gif'})
        
        filename = secure_filename(image_file.filename)
        if not filename:
            raise FileUploadException(message='Invalid filename')
        
        extension = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
        if extension not in allowed_extensions:
            raise FileUploadException(
                message=f'File type not allowed: {extension}',
                details={'allowed_extensions': list(allowed_extensions)}
            )
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{filename}"
        filepath = os.path.join(upload_folder, filename)
        
        try:
            os.makedirs(upload_folder, exist_ok=True)
            image_file.save(filepath)
        except Exception as e:
            raise FileUploadException(message=f'Failed to save image: {str(e)}')
        
        return f'uploads/{filename}'
    
    @staticmethod
    def delete_image(image_path: str) -> None:
        if not image_path:
            return
        
        static_folder = current_app.static_folder or 'static'
        filepath = os.path.join(static_folder, image_path)
        
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
        except Exception as e:
            current_app.logger.warning(f'Failed to delete image {filepath}: {str(e)}')
    
    @staticmethod
    def recognize_clothing_from_image(image_file) -> Dict[str, Any]:
        if not image_file or not image_file.filename:
            raise ValidationException(message='No image file provided')
        
        upload_folder = current_app.config.get('UPLOAD_FOLDER', 'static/uploads')
        filename = secure_filename(image_file.filename)
        filepath = os.path.join(upload_folder, f'temp_{filename}')
        
        try:
            os.makedirs(upload_folder, exist_ok=True)
            image_file.save(filepath)
            
            result = recognize_clothing(filepath)
            return result
        except Exception as e:
            raise ImageProcessingException(message=f'Failed to process image: {str(e)}')
        finally:
            if os.path.exists(filepath):
                try:
                    os.remove(filepath)
                except:
                    pass
    
    @staticmethod
    def get_clothes_by_criteria(
        clothing_type: Optional[str] = None,
        color: Optional[str] = None,
        style: Optional[str] = None,
        season: Optional[str] = None,
        occasion: Optional[str] = None,
        is_favorite: Optional[bool] = None,
        is_used: bool = True
    ) -> List[Clothing]:
        query = Clothing.query
        
        if is_used is not None:
            query = query.filter_by(is_used=is_used)
        if clothing_type:
            query = query.filter_by(type=clothing_type)
        if color:
            query = query.filter_by(color=color)
        if style:
            query = query.filter_by(style=style)
        if season:
            query = query.filter_by(season=season)
        if occasion:
            query = query.filter_by(occasion=occasion)
        if is_favorite is not None:
            query = query.filter_by(is_favorite=is_favorite)
        
        return query.order_by(Clothing.created_at.desc()).all()
