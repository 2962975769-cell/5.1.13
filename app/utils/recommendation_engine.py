from app.models import Clothing
from app import db
import random
from collections import defaultdict

COLOR_COMPLEMENTARY = {
    '红色': ['绿色', '青色'],
    '橙色': ['蓝色', '紫色'],
    '黄色': ['紫色', '蓝色'],
    '绿色': ['红色', '粉色'],
    '青色': ['红色', '粉色'],
    '蓝色': ['橙色', '黄色'],
    '紫色': ['黄色', '橙色'],
    '粉色': ['绿色', '青色'],
}

COLOR_SIMILAR = {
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

COLOR_NEUTRAL = ['白色', '黑色', '灰色', '银色', '金色', '米色']

CLOTHING_CATEGORIES = {
    'upper': ['T恤', '衬衫', '卫衣', '毛衣', '外套', '夹克', '西装'],
    'lower': ['裤子', '牛仔裤', '短裤', '裙子'],
    'full': ['连衣裙'],
    'outer': ['外套', '夹克', '西装'],
    'footwear': ['鞋子', '靴子', '运动鞋'],
    'accessory': ['围巾', '帽子', '包包', '配饰']
}

OCCASION_PREFERENCES = {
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

WARMTH_LEVEL_TO_CLOTHING = {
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

class RecommendationEngine:
    def __init__(self):
        self.clothes = self._load_clothes()
    
    def _load_clothes(self):
        return Clothing.query.filter_by(is_used=True).all()
    
    def _categorize_clothes(self):
        categorized = {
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
    
    def _filter_by_occasion(self, clothes_list, occasion):
        if occasion not in OCCASION_PREFERENCES:
            return clothes_list
        
        prefs = OCCASION_PREFERENCES[occasion]
        
        scored = []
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
    
    def _filter_by_weather(self, clothes_list, warmth_level, is_rainy, is_snowy):
        if warmth_level not in WARMTH_LEVEL_TO_CLOTHING:
            warmth_level = 3
        
        allowed_types = set()
        for types in WARMTH_LEVEL_TO_CLOTHING[warmth_level].values():
            allowed_types.update(types)
        
        filtered = []
        for clothing in clothes_list:
            if clothing.type in allowed_types:
                if clothing.season in ['四季', '春秋']:
                    filtered.append(clothing)
                elif warmth_level <= 2 and clothing.season == '夏季':
                    filtered.append(clothing)
                elif warmth_level >= 3 and clothing.season == '冬季':
                    filtered.append(clothing)
                elif warmth_level == 2 and clothing.season == '春季':
                    filtered.append(clothing)
                elif warmth_level == 3 and clothing.season == '秋季':
                    filtered.append(clothing)
        
        if not filtered:
            filtered = [c for c in clothes_list if c.type in allowed_types]
        
        return filtered if filtered else clothes_list
    
    def _check_color_compatibility(self, color1, color2):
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
    
    def _score_outfit(self, outfit, occasion):
        score = 0
        
        items = outfit.get('items', [])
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
    
    def _generate_possible_outfits(self, categorized, occasion, warmth_level):
        outfits = []
        
        uppers = categorized['upper']
        lowers = categorized['lower']
        fulls = categorized['full']
        outers = categorized['outer']
        footwears = categorized['footwear']
        
        for full in fulls:
            for footwear in footwears:
                if self._check_color_compatibility(full.color, footwear.color):
                    outfit_items = [full, footwear]
                    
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
    
    def generate_outfits(self, weather_data=None, occasion='日常', num_outfits=3):
        if not self.clothes:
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
        
        selected_outfits = []
        for outfit in outfits[:num_outfits]:
            selected_outfits.append({
                'type': outfit['type'],
                'items': [item.to_dict() for item in outfit['items']],
                'score': outfit['score'],
                'recommendation_reason': self._generate_reason(outfit, occasion, weather_data)
            })
        
        return selected_outfits
    
    def _generate_reason(self, outfit, occasion, weather_data):
        reasons = []
        
        colors = [item['color'] if isinstance(item, dict) else item.color 
                  for item in outfit['items']]
        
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
        
        if weather_data:
            temp = weather_data.get('feels_like', weather_data.get('temperature', 20))
            if temp < 10:
                reasons.append('考虑到天气较冷，已为您选择保暖的衣物')
            elif temp > 25:
                reasons.append('考虑到天气炎热，已为您选择轻薄透气的衣物')
            
            if weather_data.get('is_rainy'):
                reasons.append('今日有雨，建议携带雨具')
        
        if not reasons:
            reasons.append('色彩搭配协调，适合日常穿着')
        
        return '；'.join(reasons)
    
    def get_color_suggestions(self, base_color):
        suggestions = {
            'complementary': [],
            'similar': [],
            'neutral': []
        }
        
        if base_color in COLOR_COMPLEMENTARY:
            suggestions['complementary'] = COLOR_COMPLEMENTARY[base_color]
        
        if base_color in COLOR_SIMILAR:
            suggestions['similar'] = COLOR_SIMILAR[base_color]
        
        suggestions['neutral'] = COLOR_NEUTRAL
        
        return suggestions
    
    def get_outfit_statistics(self):
        if not self.clothes:
            return {
                'total': 0,
                'possible_outfits': 0,
                'most_versatile': [],
                'style_distribution': {}
            }
        
        categorized = self._categorize_clothes()
        
        upper_count = len(categorized['upper'])
        lower_count = len(categorized['lower'])
        full_count = len(categorized['full'])
        
        possible_outfits = upper_count * lower_count + full_count
        
        style_distribution = defaultdict(int)
        color_distribution = defaultdict(int)
        
        for clothing in self.clothes:
            style_distribution[clothing.style] += 1
            color_distribution[clothing.color] += 1
        
        versatile_clothes = []
        for clothing in self.clothes:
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
            'total': len(self.clothes),
            'possible_outfits': possible_outfits,
            'most_versatile': versatile_clothes[:5],
            'style_distribution': dict(style_distribution),
            'color_distribution': dict(color_distribution)
        }
