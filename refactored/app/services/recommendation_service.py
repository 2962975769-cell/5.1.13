from typing import Optional, List, Dict, Any
from datetime import date
from flask import current_app

from app.models import Clothing
from app.utils.exceptions import ExternalAPIException
from app.utils.weather import get_weather
from app.utils.recommendation_engine import RecommendationEngine, MockClothing


class RecommendationService:
    
    @staticmethod
    def get_weather_info(city: Optional[str] = None) -> Dict[str, Any]:
        if not city:
            city = current_app.config.get('DEFAULT_CITY', 'Beijing')
        
        try:
            return get_weather(city)
        except Exception as e:
            current_app.logger.error(f'Failed to get weather for {city}: {str(e)}')
            raise ExternalAPIException(
                message='Failed to retrieve weather data',
                details={'city': city, 'error': str(e)}
            )
    
    @staticmethod
    def generate_outfits(
        city: Optional[str] = None,
        occasion: str = '日常',
        num_outfits: int = 3
    ) -> Dict[str, Any]:
        weather_data = RecommendationService.get_weather_info(city)
        
        clothes = Clothing.get_all(include_unused=False)
        
        if not clothes:
            current_app.logger.warning('No clothes available for recommendation')
            return {
                'weather': weather_data,
                'occasion': occasion,
                'outfits': [],
                'message': 'No clothes available. Please add clothes to your wardrobe first.'
            }
        
        mock_clothes = [MockClothing(c.to_dict()) for c in clothes]
        
        engine = RecommendationEngine(mock_clothes)
        
        try:
            outfits = engine.generate_outfits(
                weather_data=weather_data,
                occasion=occasion,
                num_outfits=num_outfits
            )
        except Exception as e:
            current_app.logger.error(f'Failed to generate outfits: {str(e)}')
            return {
                'weather': weather_data,
                'occasion': occasion,
                'outfits': [],
                'message': f'Failed to generate recommendations: {str(e)}'
            }
        
        return {
            'weather': weather_data,
            'occasion': occasion,
            'outfits': outfits,
            'total_available': len(clothes)
        }
    
    @staticmethod
    def get_color_guide() -> Dict[str, Any]:
        from app.utils.recommendation_engine import (
            COLOR_COMPLEMENTARY, COLOR_SIMILAR, COLOR_NEUTRAL
        )
        
        return {
            'complementary_colors': COLOR_COMPLEMENTARY,
            'similar_colors': COLOR_SIMILAR,
            'neutral_colors': COLOR_NEUTRAL,
            'rules': {
                '经典搭配': [
                    ('黑白灰', '永恒经典，永不过时'),
                    ('蓝白', '清新自然，适合春夏'),
                    ('卡其+白', '休闲舒适，日常首选')
                ],
                '色系搭配': [
                    ('同色系', '深浅不同的同一种颜色，高级感十足'),
                    ('邻近色', '色轮上相邻的颜色，和谐自然'),
                    ('对比色', '色轮上相对的颜色，鲜明活力')
                ],
                '季节搭配': [
                    ('春季', '明亮的浅色调，如粉色、淡蓝、嫩绿'),
                    ('夏季', '清新的冷色调，如白色、浅灰、薄荷绿'),
                    ('秋季', '温暖的大地色系，如驼色、焦糖、砖红'),
                    ('冬季', '深沉的暖色调，如黑色、深蓝、酒红')
                ]
            }
        }
    
    @staticmethod
    def get_outfit_statistics() -> Dict[str, Any]:
        clothes = Clothing.get_all(include_unused=False)
        
        if not clothes:
            return {
                'total': 0,
                'possible_outfits': 0,
                'by_type': {},
                'by_color': {},
                'by_style': {},
                'most_versatile': []
            }
        
        from collections import defaultdict
        
        by_type = defaultdict(int)
        by_color = defaultdict(int)
        by_style = defaultdict(int)
        
        uppers = 0
        lowers = 0
        fulls = 0
        
        upper_types = {'T恤', '衬衫', '卫衣', '毛衣', '外套', '夹克', '西装'}
        lower_types = {'裤子', '牛仔裤', '短裤', '裙子'}
        full_types = {'连衣裙'}
        
        for clothing in clothes:
            by_type[clothing.type] += 1
            by_color[clothing.color] += 1
            by_style[clothing.style] += 1
            
            if clothing.type in upper_types:
                uppers += 1
            if clothing.type in lower_types:
                lowers += 1
            if clothing.type in full_types:
                fulls += 1
        
        possible_outfits = uppers * lowers + fulls
        
        versatile_clothes = []
        for clothing in clothes:
            versatility_score = 0
            
            if clothing.color in COLOR_NEUTRAL:
                versatility_score += 3
            if clothing.season == '四季':
                versatility_score += 2
            if clothing.occasion == '日常':
                versatility_score += 1
            
            versatile_clothes.append({
                'clothing': clothing.to_dict(),
                'score': versatility_score
            })
        
        versatile_clothes.sort(key=lambda x: x['score'], reverse=True)
        
        return {
            'total': len(clothes),
            'possible_outfits': possible_outfits,
            'by_type': dict(by_type),
            'by_color': dict(by_color),
            'by_style': dict(by_style),
            'most_versatile': versatile_clothes[:5]
        }
    
    @staticmethod
    def get_clothes_for_occasion(occasion: str) -> List[Clothing]:
        occasion_preferences = {
            '工作': {'styles': ['商务', '优雅'], 'types': ['衬衫', '西装', '裤子', '裙子', '外套']},
            '约会': {'styles': ['优雅', '休闲', '文艺'], 'types': ['连衣裙', '裙子', '衬衫', 'T恤', '外套']},
            '运动': {'styles': ['运动', '休闲'], 'types': ['T恤', '卫衣', '裤子', '短裤', '运动鞋']},
            '休闲': {'styles': ['休闲', '街头', '文艺'], 'types': ['T恤', '衬衫', '卫衣', '裤子', '牛仔裤', '外套']},
            '聚会': {'styles': ['优雅', '复古', '街头'], 'types': ['连衣裙', '衬衫', '外套', '裙子']},
            '旅行': {'styles': ['休闲', '运动'], 'types': ['T恤', '衬衫', '外套', '裤子', '运动鞋']},
            '正式场合': {'styles': ['商务', '优雅'], 'types': ['西装', '衬衫', '外套', '裙子', '连衣裙']},
        }
        
        prefs = occasion_preferences.get(occasion, occasion_preferences['日常'])
        
        clothes = Clothing.get_all(include_unused=False)
        
        scored = []
        for clothing in clothes:
            score = 0
            if clothing.style in prefs['styles']:
                score += 3
            if clothing.type in prefs['types']:
                score += 2
            if clothing.occasion == occasion:
                score += 4
            scored.append((clothing, score))
        
        scored.sort(key=lambda x: x[1], reverse=True)
        
        return [item[0] for item in scored]


COLOR_NEUTRAL = ['白色', '黑色', '灰色', '银色', '金色', '米色']
