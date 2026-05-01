import logging
from flask import Blueprint, render_template, jsonify, request, current_app
from flask_login import current_user

from app.utils.weather import get_weather
from app.models import Clothing
from app.utils.exceptions import ExternalAPIException

logger = logging.getLogger(__name__)

main = Blueprint('main', __name__)


@main.route('/')
def index():
    return render_template('index.html')


@main.route('/weather')
def weather():
    city = request.args.get('city', None)
    
    try:
        weather_data = get_weather(city)
        return jsonify(weather_data)
    except ExternalAPIException as e:
        logger.error(f'Weather API error: {e.message}')
        return jsonify({
            'error': '无法获取天气数据',
            'is_mock': True,
            'message': e.message
        }), 503
    except Exception as e:
        logger.error(f'Unexpected error in weather endpoint: {str(e)}', exc_info=True)
        return jsonify({
            'error': '获取天气数据时发生错误',
            'is_mock': True
        }), 500


@main.route('/api/wardrobe-stats')
def wardrobe_stats():
    try:
        stats = {
            'total': Clothing.count(),
            'favorites': Clothing.count_favorites(),
            'by_type': Clothing.count_by_type(),
            'by_color': Clothing.count_by_color(),
            'by_style': Clothing.count_by_style(),
        }
        return jsonify(stats)
    except Exception as e:
        logger.error(f'Failed to get wardrobe stats: {str(e)}', exc_info=True)
        return jsonify({'error': '获取衣橱统计失败'}), 500
