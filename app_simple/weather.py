import requests
from datetime import datetime
import json

WEATHER_CODE_MAP = {
    200: {'desc': '雷阵雨', 'icon': '⛈️'},
    800: {'desc': '晴天', 'icon': '☀️'},
    801: {'desc': '多云', 'icon': '⛅'},
    802: {'desc': '多云', 'icon': '⛅'},
    803: {'desc': '阴天', 'icon': '☁️'},
    804: {'desc': '阴天', 'icon': '☁️'},
    500: {'desc': '小雨', 'icon': '🌧️'},
    501: {'desc': '中雨', 'icon': '🌧️'},
    600: {'desc': '小雪', 'icon': '🌨️'},
}

def get_season_by_month(month):
    if month in [3, 4, 5]:
        return '春季'
    elif month in [6, 7, 8]:
        return '夏季'
    elif month in [9, 10, 11]:
        return '秋季'
    else:
        return '冬季'

def get_warmth_level(temp):
    if temp < -10:
        return 5
    elif temp < 0:
        return 4
    elif temp < 10:
        return 3
    elif temp < 20:
        return 2
    else:
        return 1

def get_weather_info(code):
    return WEATHER_CODE_MAP.get(code, {'desc': '未知', 'icon': '🌤️'})

def is_rainy(weather_code):
    return 200 <= weather_code < 600

def is_snowy(weather_code):
    return 600 <= weather_code < 700

def is_windy(wind_speed):
    return wind_speed > 10

def get_weather(city='Beijing'):
    current_month = datetime.now().month
    season = get_season_by_month(current_month)
    
    if season == '春季':
        temp = 15
        feels_like = 14
    elif season == '夏季':
        temp = 28
        feels_like = 30
    elif season == '秋季':
        temp = 20
        feels_like = 19
    else:
        temp = 5
        feels_like = 3
    
    weather_code = 800
    weather_info = get_weather_info(weather_code)
    
    result = {
        'city': city,
        'temperature': temp,
        'feels_like': feels_like,
        'humidity': 50,
        'wind_speed': 5,
        'description': weather_info['desc'],
        'icon': weather_info['icon'],
        'season': season,
        'warmth_level': get_warmth_level(feels_like),
        'is_rainy': False,
        'is_snowy': False,
        'is_windy': False,
        'is_mock': True,
        'clothing_suggestion': generate_clothing_suggestion(
            feels_like, False, False, False
        )
    }
    
    return result

def generate_clothing_suggestion(temp, is_rainy, is_snowy, is_windy):
    suggestions = []
    
    if temp < -10:
        suggestions.extend([
            '建议穿着：羽绒服、厚毛衣、加绒裤、雪地靴',
            '必备配饰：围巾、手套、帽子'
        ])
    elif temp < 0:
        suggestions.extend([
            '建议穿着：厚羽绒服或棉服、毛衣、厚裤子',
            '必备配饰：围巾、手套'
        ])
    elif temp < 10:
        suggestions.extend([
            '建议穿着：外套（风衣/夹克）、毛衣或卫衣、长裤',
            '可选配饰：围巾'
        ])
    elif temp < 20:
        suggestions.extend([
            '建议穿着：薄外套或衬衫、T恤、长裤',
            '早晚温差大，建议多带一件外套'
        ])
    else:
        suggestions.extend([
            '建议穿着：T恤、衬衫、短裤或薄长裤',
            '注意防晒和补水'
        ])
    
    if is_rainy:
        suggestions.append('雨天建议携带雨伞，选择防水鞋子')
    if is_snowy:
        suggestions.append('雪天注意防滑，选择防滑鞋')
    if is_windy:
        suggestions.append('大风天气建议穿着防风外套')
    
    return suggestions
