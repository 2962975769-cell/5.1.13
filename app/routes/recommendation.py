from flask import Blueprint, render_template, request, jsonify
from app.utils.recommendation_engine import RecommendationEngine
from app.utils.weather import get_weather
from app.models import Clothing
from config import Config

recommendation = Blueprint('recommendation', __name__)

@recommendation.route('/')
def index():
    return render_template('recommendation/index.html')

@recommendation.route('/generate', methods=['GET', 'POST'])
def generate():
    city = request.args.get('city', Config.DEFAULT_CITY)
    occasion = request.args.get('occasion', '日常')
    
    weather_data = get_weather(city)
    
    engine = RecommendationEngine()
    outfits = engine.generate_outfits(
        weather_data=weather_data,
        occasion=occasion,
        num_outfits=3
    )
    
    return render_template('recommendation/result.html', 
                          outfits=outfits, 
                          weather=weather_data,
                          occasion=occasion)

@recommendation.route('/api/generate', methods=['POST'])
def api_generate():
    data = request.get_json()
    city = data.get('city', Config.DEFAULT_CITY)
    occasion = data.get('occasion', '日常')
    
    weather_data = get_weather(city)
    
    engine = RecommendationEngine()
    outfits = engine.generate_outfits(
        weather_data=weather_data,
        occasion=occasion,
        num_outfits=3
    )
    
    return jsonify({
        'weather': weather_data,
        'occasion': occasion,
        'outfits': outfits
    })

@recommendation.route('/color-guide')
def color_guide():
    color_rules = {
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
    
    return render_template('recommendation/color_guide.html', color_rules=color_rules)
