import os
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List
import json

from flask import current_app

from app.utils.exceptions import ExternalAPIException, ConfigurationException


logger = logging.getLogger(__name__)


WEATHER_CODE_MAP: Dict[int, Dict[str, str]] = {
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


def get_season_by_month(month: int) -> str:
    if month in [3, 4, 5]:
        return '春季'
    elif month in [6, 7, 8]:
        return '夏季'
    elif month in [9, 10, 11]:
        return '秋季'
    else:
        return '冬季'


def get_warmth_level(temp: float) -> int:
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


def get_weather_info(code: int) -> Dict[str, str]:
    return WEATHER_CODE_MAP.get(code, {'desc': '未知', 'icon': '🌤️'})


def is_rainy(weather_code: int) -> bool:
    return 200 <= weather_code < 600


def is_snowy(weather_code: int) -> bool:
    return 600 <= weather_code < 700


def is_windy(wind_speed: float) -> bool:
    return wind_speed > 10


def generate_clothing_suggestion(
    temp: float,
    is_rainy: bool,
    is_snowy: bool,
    is_windy: bool
) -> List[str]:
    suggestions: List[str] = []
    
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


def get_mock_weather(city: str = 'Beijing') -> Dict[str, Any]:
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
    
    result: Dict[str, Any] = {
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


def fetch_weather_from_api(city: str, api_key: str) -> Dict[str, Any]:
    try:
        import requests
    except ImportError:
        logger.warning('requests library not available, using mock weather')
        return get_mock_weather(city)
    
    base_url = 'https://api.openweathermap.org/data/2.5/weather'
    
    params = {
        'q': city,
        'appid': api_key,
        'units': 'metric',
        'lang': 'zh_cn'
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        temp = data['main']['temp']
        feels_like = data['main']['feels_like']
        humidity = data['main']['humidity']
        wind_speed = data['wind']['speed']
        weather_code = data['weather'][0]['id']
        description = data['weather'][0]['description']
        
        weather_info = get_weather_info(weather_code)
        icon = weather_info.get('icon', '🌤️')
        
        current_month = datetime.now().month
        season = get_season_by_month(current_month)
        
        rainy = is_rainy(weather_code)
        snowy = is_snowy(weather_code)
        windy = is_windy(wind_speed)
        
        result: Dict[str, Any] = {
            'city': city,
            'temperature': temp,
            'feels_like': feels_like,
            'humidity': humidity,
            'wind_speed': wind_speed,
            'description': description,
            'icon': icon,
            'season': season,
            'warmth_level': get_warmth_level(feels_like),
            'is_rainy': rainy,
            'is_snowy': snowy,
            'is_windy': windy,
            'is_mock': False,
            'clothing_suggestion': generate_clothing_suggestion(
                feels_like, rainy, snowy, windy
            )
        }
        
        logger.info(f'Successfully fetched weather for {city}')
        return result
        
    except requests.exceptions.Timeout:
        logger.error(f'Weather API request timed out for {city}')
        raise ExternalAPIException(
            message='Weather API request timed out',
            details={'city': city}
        )
    except requests.exceptions.RequestException as e:
        logger.error(f'Weather API request failed for {city}: {str(e)}')
        raise ExternalAPIException(
            message=f'Failed to fetch weather data: {str(e)}',
            details={'city': city}
        )
    except (KeyError, ValueError) as e:
        logger.error(f'Failed to parse weather API response: {str(e)}')
        raise ExternalAPIException(
            message='Failed to parse weather data',
            details={'error': str(e)}
        )


def get_weather(city: Optional[str] = None) -> Dict[str, Any]:
    if city is None:
        try:
            city = current_app.config.get('DEFAULT_CITY', 'Beijing')
        except RuntimeError:
            city = 'Beijing'
    
    try:
        api_key: Optional[str] = None
        try:
            api_key = current_app.config.get('WEATHER_API_KEY')
        except RuntimeError:
            api_key = os.environ.get('WEATHER_API_KEY')
        
        if not api_key:
            logger.warning('WEATHER_API_KEY not configured, using mock weather data')
            return get_mock_weather(city)
        
        return fetch_weather_from_api(city, api_key)
        
    except ExternalAPIException:
        logger.warning(f'Weather API failed, falling back to mock data for {city}')
        return get_mock_weather(city)
    except Exception as e:
        logger.error(f'Unexpected error in get_weather: {str(e)}', exc_info=True)
        return get_mock_weather(city)
