import requests
from datetime import datetime
from config import Config
import json

WEATHER_CODE_MAP = {
    200: {'desc': '雷阵雨', 'icon': '⛈️'},
    201: {'desc': '雷阵雨', 'icon': '⛈️'},
    202: {'desc': '雷阵雨', 'icon': '⛈️'},
    210: {'desc': '雷阵雨', 'icon': '⛈️'},
    211: {'desc': '雷阵雨', 'icon': '⛈️'},
    212: {'desc': '雷阵雨', 'icon': '⛈️'},
    221: {'desc': '雷阵雨', 'icon': '⛈️'},
    230: {'desc': '雷阵雨', 'icon': '⛈️'},
    231: {'desc': '雷阵雨', 'icon': '⛈️'},
    232: {'desc': '雷阵雨', 'icon': '⛈️'},
    300: {'desc': '毛毛雨', 'icon': '🌧️'},
    301: {'desc': '毛毛雨', 'icon': '🌧️'},
    302: {'desc': '毛毛雨', 'icon': '🌧️'},
    310: {'desc': '毛毛雨', 'icon': '🌧️'},
    311: {'desc': '毛毛雨', 'icon': '🌧️'},
    312: {'desc': '毛毛雨', 'icon': '🌧️'},
    313: {'desc': '毛毛雨', 'icon': '🌧️'},
    314: {'desc': '毛毛雨', 'icon': '🌧️'},
    321: {'desc': '毛毛雨', 'icon': '🌧️'},
    500: {'desc': '小雨', 'icon': '🌧️'},
    501: {'desc': '中雨', 'icon': '🌧️'},
    502: {'desc': '大雨', 'icon': '🌧️'},
    503: {'desc': '暴雨', 'icon': '🌧️'},
    504: {'desc': '大暴雨', 'icon': '🌧️'},
    511: {'desc': '冻雨', 'icon': '🌨️'},
    520: {'desc': '小雨', 'icon': '🌧️'},
    521: {'desc': '小雨', 'icon': '🌧️'},
    522: {'desc': '大雨', 'icon': '🌧️'},
    531: {'desc': '阵雨', 'icon': '🌧️'},
    600: {'desc': '小雪', 'icon': '🌨️'},
    601: {'desc': '中雪', 'icon': '🌨️'},
    602: {'desc': '大雪', 'icon': '🌨️'},
    611: {'desc': '雨夹雪', 'icon': '🌨️'},
    612: {'desc': '雨夹雪', 'icon': '🌨️'},
    613: {'desc': '雨夹雪', 'icon': '🌨️'},
    615: {'desc': '雨夹雪', 'icon': '🌨️'},
    616: {'desc': '雨夹雪', 'icon': '🌨️'},
    620: {'desc': '小雪', 'icon': '🌨️'},
    621: {'desc': '中雪', 'icon': '🌨️'},
    622: {'desc': '大雪', 'icon': '🌨️'},
    701: {'desc': '雾', 'icon': '🌫️'},
    711: {'desc': '烟', 'icon': '🌫️'},
    721: {'desc': '霾', 'icon': '🌫️'},
    731: {'desc': '沙尘', 'icon': '🌫️'},
    741: {'desc': '雾', 'icon': '🌫️'},
    751: {'desc': '沙尘', 'icon': '🌫️'},
    761: {'desc': '沙尘', 'icon': '🌫️'},
    762: {'desc': '火山灰', 'icon': '🌫️'},
    771: {'desc': '暴风', 'icon': '🌪️'},
    781: {'desc': '龙卷风', 'icon': '🌪️'},
    800: {'desc': '晴天', 'icon': '☀️'},
    801: {'desc': '多云', 'icon': '⛅'},
    802: {'desc': '多云', 'icon': '⛅'},
    803: {'desc': '阴天', 'icon': '☁️'},
    804: {'desc': '阴天', 'icon': '☁️'},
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

def get_weather(city=None):
    if city is None:
        city = Config.DEFAULT_CITY
    
    api_key = Config.WEATHER_API_KEY
    
    if not api_key or api_key == 'your-openweathermap-api-key':
        return get_mock_weather(city)
    
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather"
        params = {
            'q': city,
            'appid': api_key,
            'units': 'metric',
            'lang': 'zh_cn'
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        weather_code = data['weather'][0]['id']
        weather_info = get_weather_info(weather_code)
        
        current_month = datetime.now().month
        season = get_season_by_month(current_month)
        
        temp = data['main']['temp']
        feels_like = data['main']['feels_like']
        humidity = data['main']['humidity']
        wind_speed = data['wind']['speed']
        
        result = {
            'city': city,
            'temperature': temp,
            'feels_like': feels_like,
            'humidity': humidity,
            'wind_speed': wind_speed,
            'description': weather_info['desc'],
            'icon': weather_info['icon'],
            'season': season,
            'warmth_level': get_warmth_level(feels_like),
            'is_rainy': is_rainy(weather_code),
            'is_snowy': is_snowy(weather_code),
            'is_windy': is_windy(wind_speed),
            'clothing_suggestion': generate_clothing_suggestion(
                feels_like, is_rainy(weather_code), is_snowy(weather_code), is_windy(wind_speed)
            )
        }
        
        return result
        
    except Exception as e:
        return get_mock_weather(city, error=str(e))

def get_mock_weather(city, error=None):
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
    
    if error:
        result['error'] = error
        result['error_message'] = '使用模拟数据，如需真实天气请配置API密钥'
    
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

def get_forecast(city, days=5):
    api_key = Config.WEATHER_API_KEY
    
    if not api_key or api_key == 'your-openweathermap-api-key':
        return get_mock_forecast(city, days)
    
    try:
        url = f"https://api.openweathermap.org/data/2.5/forecast"
        params = {
            'q': city,
            'appid': api_key,
            'units': 'metric',
            'lang': 'zh_cn'
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        daily_forecast = []
        for item in data['list'][::8]:
            weather_code = item['weather'][0]['id']
            weather_info = get_weather_info(weather_code)
            temp = item['main']['temp']
            
            daily_forecast.append({
                'date': datetime.fromtimestamp(item['dt']).strftime('%Y-%m-%d'),
                'temperature': temp,
                'description': weather_info['desc'],
                'icon': weather_info['icon'],
                'is_rainy': is_rainy(weather_code),
                'is_snowy': is_snowy(weather_code)
            })
            
            if len(daily_forecast) >= days:
                break
        
        return {
            'city': city,
            'forecast': daily_forecast
        }
        
    except Exception as e:
        return get_mock_forecast(city, days)

def get_mock_forecast(city, days):
    from datetime import datetime, timedelta
    
    current_month = datetime.now().month
    season = get_season_by_month(current_month)
    
    if season == '春季':
        base_temp = 15
        temp_variation = 5
    elif season == '夏季':
        base_temp = 28
        temp_variation = 3
    elif season == '秋季':
        base_temp = 20
        temp_variation = 4
    else:
        base_temp = 5
        temp_variation = 6
    
    forecast = []
    for i in range(days):
        date = (datetime.now() + timedelta(days=i)).strftime('%Y-%m-%d')
        temp = base_temp + (i % 3 - 1) * temp_variation
        
        if i % 4 == 0:
            weather_code = 802
        elif i % 5 == 0:
            weather_code = 500
        else:
            weather_code = 800
        
        weather_info = get_weather_info(weather_code)
        
        forecast.append({
            'date': date,
            'temperature': temp,
            'description': weather_info['desc'],
            'icon': weather_info['icon'],
            'is_rainy': is_rainy(weather_code),
            'is_snowy': is_snowy(weather_code)
        })
    
    return {
        'city': city,
        'forecast': forecast,
        'is_mock': True
    }
