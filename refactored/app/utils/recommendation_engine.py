import random
import logging
from collections import defaultdict
from typing import Dict, Any, List, Optional, Tuple, Set
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


COLOR_COMPLEMENTARY: Dict[str, List[str]] = {
    '红色': ['绿色', '青色'],
    '橙色': ['蓝色', '紫色'],
    '黄色': ['紫色', '蓝色'],
    '绿色': ['红色', '粉色'],
    '青色': ['红色', '粉色'],
    '蓝色': ['橙色', '黄色'],
    '紫色': ['黄色', '橙色'],
    '粉色': ['绿色', '青色'],
}

COLOR_SIMILAR: Dict[str, List[str]] = {
    '红色': ['橙色', '粉色'],
    '橙色': ['红色', '黄色', '棕色'],
    '黄色': ['橙色', '米色', '金色'],
    '绿色': ['青色', '蓝色'],
    '青色': ['绿色', '蓝色'],
    '蓝色': ['紫色', '青色', '绿色'],
    '紫色': ['蓝色', '粉色'],
    '粉色': ['红色', '紫色'],
    '棕色': ['橙色', '卡其色', '驼色'],
    '卡其色': ['棕色', '米色', '驼色'],
    '驼色': ['棕色', '卡其色', '米色'],
    '米色': ['白色', '卡其色', '驼色'],
}

COLOR_NEUTRAL: List[str] = ['白色', '黑色', '灰色', '银色', '金色', '米色']

CLOTHING_CATEGORIES: Dict[str, List[str]] = {
    'upper': ['T恤', '衬衫', '卫衣', '毛衣', '外套', '夹克', '西装'],
    'lower': ['裤子', '牛仔裤', '短裤', '裙子'],
    'full': ['连衣裙'],
    'outer': ['外套', '夹克', '西装'],
    'footwear': ['鞋子', '靴子', '运动鞋'],
    'accessory': ['围巾', '帽子', '包包', '配饰']
}

OCCASION_PREFERENCES: Dict[str, Dict[str, List[str]]] = {
    '工作': {
        'styles': ['商务', '优雅'],
        'colors': ['黑色', '白色', '灰色', '蓝色', '棕色', '卡其色'],
        'types': ['衬衫', '西装', '裤子', '裙子', '外套']
    },
    '约会': {
        'styles': ['优雅', '休闲', '文艺'],
        'colors': ['粉色', '红色', '白色', '蓝色', '紫色', '米色'],
        'types': ['连衣裙', '裙子', '衬衫', 'T恤', '外套']
    },
    '运动': {
        'styles': ['运动', '休闲'],
        'colors': ['黑色', '白色', '灰色', '红色', '蓝色', '绿色'],
        'types': ['T恤', '卫衣', '裤子', '短裤', '运动鞋']
    },
    '休闲': {
        'styles': ['休闲', '街头', '文艺'],
        'colors': ['白色', '黑色', '灰色', '蓝色', '绿色', '棕色'],
        'types': ['T恤', '衬衫', '卫衣', '裤子', '牛仔裤', '外套']
    },
    '聚会': {
        'styles': ['优雅', '复古', '街头'],
        'colors': ['红色', '黑色', '金色', '银色', '紫色', '蓝色'],
        'types': ['连衣裙', '衬衫', '外套', '裙子']
    },
    '旅行': {
        'styles': ['休闲', '运动'],
        'colors': ['白色', '蓝色', '绿色', '灰色'],
        'types': ['T恤', '衬衫', '外套', '裤子', '运动鞋']
    },
    '正式场合': {
        'styles': ['商务', '优雅'],
        'colors': ['黑色', '白色', '灰色', '深蓝色', '驼色'],
        'types': ['西装', '衬衫', '外套', '裙子', '连衣裙']
    },
    '日常': {
        'styles': ['休闲', '优雅', '运动'],
        'colors': ['白色', '黑色', '灰色', '蓝色', '棕色', '绿色'],
        'types': ['T恤', '衬衫', '卫衣', '裤子', '外套']
    }
}

WARMTH_LEVEL_TO_CLOTHING: Dict[int, Dict[str, List[str]]] = {
    1: {
        'upper': ['T恤', '衬衫'],
        'outer': [],
        'lower': ['裤子', '牛仔裤', '短裤', '裙子'],
        'footwear': ['鞋子', '运动鞋']
    },
    2: {
        'upper': ['T恤', '衬衫', '卫衣'],
        'outer': ['外套', '夹克'],
        'lower': ['裤子', '牛仔裤', '裙子'],
        'footwear': ['鞋子', '运动鞋']
    },
    3: {
        'upper': ['衬衫', '卫衣', '毛衣'],
        'outer': ['外套', '夹克', '西装'],
        'lower': ['裤子', '牛仔裤'],
        'footwear': ['鞋子', '运动鞋', '靴子']
    },
    4: {
        'upper': ['毛衣', '卫衣'],
        'outer': ['外套', '夹克'],
        'lower': ['裤子', '牛仔裤'],
        'footwear': ['鞋子', '靴子']
    },
    5: {
        'upper': ['毛衣'],
        'outer': ['外套', '夹克'],
        'lower': ['裤子'],
        'footwear': ['靴子']
    }
}


@dataclass
class MockClothing:
    id: int = 0
    name: str = '未命名'
    type: str = 'T恤'
    color: str = '白色'
    style: str = '休闲'
    season: str = '四季'
    occasion: str = '日常'
    image_path: Optional[str] = None
    is_favorite: bool = False
    is_used: bool = True
    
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
            'is_used': self.is_used
        }


class RecommendationEngine:
    def __init__(self, clothes_list: Optional[List[Any]] = None):
        if clothes_list is None:
            self.clothes: List[MockClothing] = self._get_sample_clothes()
        else:
            self.clothes: List[MockClothing] = [
                MockClothing(c) if not isinstance(c, MockClothing) else c 
                for c in clothes_list
            ]
        logger.info(f'RecommendationEngine initialized with {len(self.clothes)} clothing items')
    
    def _get_sample_clothes(self) -> List[MockClothing]:
        sample_data: List[Dict[str, Any]] = [
            {'id': 1, 'name': '白色T恤', 'type': 'T恤', 'color': '白色', 'style': '休闲', 'season': '夏季', 'occasion': '日常', 'is_favorite': False, 'is_used': True},
            {'id': 2, 'name': '蓝色牛仔裤', 'type': '牛仔裤', 'color': '蓝色', 'style': '休闲', 'season': '四季', 'occasion': '日常', 'is_favorite': False, 'is_used': True},
            {'id': 3, 'name': '黑色西装外套', 'type': '西装', 'color': '黑色', 'style': '商务', 'season': '春秋', 'occasion': '工作', 'is_favorite': True, 'is_used': True},
            {'id': 4, 'name': '白色衬衫', 'type': '衬衫', 'color': '白色', 'style': '商务', 'season': '四季', 'occasion': '工作', 'is_favorite': False, 'is_used': True},
            {'id': 5, 'name': '红色连衣裙', 'type': '连衣裙', 'color': '红色', 'style': '优雅', 'season': '夏季', 'occasion': '约会', 'is_favorite': True, 'is_used': True},
            {'id': 6, 'name': '灰色卫衣', 'type': '卫衣', 'color': '灰色', 'style': '休闲', 'season': '春秋', 'occasion': '日常', 'is_favorite': False, 'is_used': True},
            {'id': 7, 'name': '黑色运动鞋', 'type': '运动鞋', 'color': '黑色', 'style': '运动', 'season': '四季', 'occasion': '运动', 'is_favorite': False, 'is_used': True},
            {'id': 8, 'name': '卡其色休闲裤', 'type': '裤子', 'color': '卡其色', 'style': '休闲', 'season': '春秋', 'occasion': '日常', 'is_favorite': False, 'is_used': True},
            {'id': 9, 'name': '蓝色衬衫', 'type': '衬衫', 'color': '蓝色', 'style': '商务', 'season': '四季', 'occasion': '工作', 'is_favorite': False, 'is_used': True},
            {'id': 10, 'name': '黑色西装裤', 'type': '裤子', 'color': '黑色', 'style': '商务', 'season': '四季', 'occasion': '工作', 'is_favorite': False, 'is_used': True},
        ]
        return [MockClothing(**data) for data in sample_data]
    
    def _categorize_clothes(self) -> Dict[str, List[MockClothing]]:
        categorized: Dict[str, List[MockClothing]] = {
            'upper': [],
            'lower': [],
            'full': [],
            'outer': [],
            'footwear': [],
            'accessory': []
        }
        
        for clothing in self.clothes:
            clothing_type = clothing.type
            added = False
            
            for category, types in CLOTHING_CATEGORIES.items():
                if clothing_type in types:
                    categorized[category].append(clothing)
                    added = True
                    break
            
            if not added:
                categorized['upper'].append(clothing)
        
        return categorized
    
    def _filter_by_occasion(self, clothes_list: List[MockClothing], occasion: str) -> List[MockClothing]:
        if occasion not in OCCASION_PREFERENCES:
            return clothes_list
        
        prefs = OCCASION_PREFERENCES[occasion]
        
        scored: List[Tuple[MockClothing, int]] = []
        for clothing in clothes_list:
            score = 0
            
            if clothing.style in prefs['styles']:
                score += 3
            if clothing.color in prefs['colors']:
                score += 2
            if clothing.type in prefs['types']:
                score += 2
            if clothing.occasion == occasion:
                score += 4
            
            scored.append((clothing, score))
        
        scored.sort(key=lambda x: x[1], reverse=True)
        
        return [item[0] for item in scored]
    
    def _filter_by_weather(
        self,
        clothes_list: List[MockClothing],
        warmth_level: int,
        is_rainy: bool,
        is_snowy: bool
    ) -> List[MockClothing]:
        if warmth_level not in WARMTH_LEVEL_TO_CLOTHING:
            warmth_level = 3
        
        allowed_types: Set[str] = set()
        for types in WARMTH_LEVEL_TO_CLOTHING[warmth_level].values():
            allowed_types.update(types)
        
        filtered: List[MockClothing] = []
        for clothing in clothes_list:
            if clothing.type in allowed_types:
                filtered.append(clothing)
        
        return filtered if filtered else clothes_list
    
    def _check_color_compatibility(self, color1: str, color2: str) -> bool:
        if color1 in COLOR_NEUTRAL or color2 in COLOR_NEUTRAL:
            return True
        
        if color1 == color2:
            return True
        
        if color1 in COLOR_COMPLEMENTARY and color2 in COLOR_COMPLEMENTARY[color1]:
            return True
        if color2 in COLOR_COMPLEMENTARY and color1 in COLOR_COMPLEMENTARY[color2]:
            return True
        
        if color1 in COLOR_SIMILAR and color2 in COLOR_SIMILAR[color1]:
            return True
        if color2 in COLOR_SIMILAR and color1 in COLOR_SIMILAR[color2]:
            return True
        
        return False
    
    def _score_outfit(self, outfit: Dict[str, Any], occasion: str) -> int:
        score = 0
        
        items: List[MockClothing] = outfit.get('items', [])
        if len(items) < 2:
            return 0
        
        colors = [item.color for item in items]
        for i in range(len(colors)):
            for j in range(i + 1, len(colors)):
                if self._check_color_compatibility(colors[i], colors[j]):
                    score += 2
        
        for item in items:
            if item.is_favorite:
                score += 1
        
        if occasion in OCCASION_PREFERENCES:
            prefs = OCCASION_PREFERENCES[occasion]
            for item in items:
                if item.style in prefs['styles']:
                    score += 1
                if item.color in prefs['colors']:
                    score += 1
        
        return score
    
    def _generate_possible_outfits(
        self,
        categorized: Dict[str, List[MockClothing]],
        occasion: str,
        warmth_level: int
    ) -> List[Dict[str, Any]]:
        outfits: List[Dict[str, Any]] = []
        
        uppers = categorized['upper']
        lowers = categorized['lower']
        fulls = categorized['full']
        outers = categorized['outer']
        footwears = categorized['footwear']
        
        for full in fulls:
            for footwear in footwears:
                if self._check_color_compatibility(full.color, footwear.color):
                    outfit_items: List[MockClothing] = [full, footwear]
                    
                    for outer in outers:
                        if self._check_color_compatibility(outer.color, full.color):
                            outfit_items.append(outer)
                            break
                    
                    outfits.append({
                        'items': outfit_items,
                        'type': '连衣裙套装'
                    })
        
        for upper in uppers:
            for lower in lowers:
                if self._check_color_compatibility(upper.color, lower.color):
                    outfit_items = [upper, lower]
                    
                    for footwear in footwears:
                        if (self._check_color_compatibility(footwear.color, upper.color) or
                            self._check_color_compatibility(footwear.color, lower.color)):
                            outfit_items.append(footwear)
                            break
                    
                    if warmth_level >= 2 and outers:
                        for outer in outers:
                            if (self._check_color_compatibility(outer.color, upper.color) or
                                self._check_color_compatibility(outer.color, lower.color)):
                                outfit_items.append(outer)
                                break
                    
                    outfits.append({
                        'items': outfit_items,
                        'type': '上下装套装'
                    })
        
        return outfits
    
    def generate_outfits(
        self,
        weather_data: Optional[Dict[str, Any]] = None,
        occasion: str = '日常',
        num_outfits: int = 3
    ) -> List[Dict[str, Any]]:
        if not self.clothes:
            logger.warning('No clothes available for recommendation')
            return []
        
        categorized = self._categorize_clothes()
        
        warmth_level = 3
        is_rainy = False
        is_snowy = False
        
        if weather_data:
            warmth_level = weather_data.get('warmth_level', 3)
            is_rainy = weather_data.get('is_rainy', False)
            is_snowy = weather_data.get('is_snowy', False)
        
        for category in categorized:
            categorized[category] = self._filter_by_weather(
                categorized[category], 
                warmth_level, 
                is_rainy, 
                is_snowy
            )
            categorized[category] = self._filter_by_occasion(
                categorized[category], 
                occasion
            )
        
        outfits = self._generate_possible_outfits(categorized, occasion, warmth_level)
        
        for outfit in outfits:
            outfit['score'] = self._score_outfit(outfit, occasion)
        
        outfits.sort(key=lambda x: x['score'], reverse=True)
        
        selected_outfits: List[Dict[str, Any]] = []
        for outfit in outfits[:num_outfits]:
            selected_outfits.append({
                'type': outfit['type'],
                'items': [item.to_dict() for item in outfit['items']],
                'score': outfit['score'],
                'recommendation_reason': self._generate_reason(outfit, occasion, weather_data)
            })
        
        logger.info(f'Generated {len(selected_outfits)} outfit recommendations for occasion: {occasion}')
        return selected_outfits
    
    def _generate_reason(
        self,
        outfit: Dict[str, Any],
        occasion: str,
        weather_data: Optional[Dict[str, Any]]
    ) -> str:
        reasons: List[str] = []
        
        colors = [
            item['color'] if isinstance(item, dict) else item.color 
            for item in outfit['items']
        ]
        
        neutral_count = sum(1 for c in colors if c in COLOR_NEUTRAL)
        if neutral_count >= 2:
            reasons.append('采用经典的中性色搭配，简约大方')
        
        for i in range(len(colors)):
            for j in range(i + 1, len(colors)):
                if (colors[i] in COLOR_COMPLEMENTARY and colors[j] in COLOR_COMPLEMENTARY[colors[i]]):
                    reasons.append(f'{colors[i]}与{colors[j]}形成互补色对比，视觉效果鲜明')
                elif (colors[i] in COLOR_SIMILAR and colors[j] in COLOR_SIMILAR[colors[i]]):
                    reasons.append(f'{colors[i]}与{colors[j]}为邻近色系，搭配和谐自然')
        
        if occasion in OCCASION_PREFERENCES:
            reasons.append(f'适合{occasion}场合')
        
        if not reasons:
            reasons.append('色彩搭配协调，适合日常穿着')
        
        return '；'.join(reasons)
