import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app

from app.models import Clothing
from app.services.recommendation_service import RecommendationService
from app.utils.exceptions import ExternalAPIException, NotFoundException

logger = logging.getLogger(__name__)

recommendation = Blueprint('recommendation', __name__)


@recommendation.route('/')
def index():
    return render_template('recommendation/index.html')


@recommendation.route('/generate')
def generate():
    city = request.args.get('city', None)
    occasion = request.args.get('occasion', '日常')
    num_outfits = request.args.get('num_outfits', 3, type=int)
    
    try:
        result = RecommendationService.generate_outfits(
            city=city,
            occasion=occasion,
            num_outfits=num_outfits
        )
        
        return render_template(
            'recommendation/result.html',
            outfits=result.get('outfits', []),
            weather=result.get('weather', {}),
            occasion=occasion,
            total_available=result.get('total_available', 0),
            message=result.get('message')
        )
        
    except ExternalAPIException as e:
        logger.error(f'Weather API error: {e.message}')
        flash('无法获取天气数据，将使用默认推荐', 'warning')
        
        try:
            result = RecommendationService.generate_outfits(
                city=None,
                occasion=occasion,
                num_outfits=num_outfits
            )
            return render_template(
                'recommendation/result.html',
                outfits=result.get('outfits', []),
                weather=result.get('weather', {}),
                occasion=occasion,
                total_available=result.get('total_available', 0)
            )
        except Exception as e2:
            logger.error(f'Failed to generate recommendations: {str(e2)}', exc_info=True)
            flash('生成穿搭推荐失败', 'error')
            return redirect(url_for('recommendation.index'))
    except Exception as e:
        logger.error(f'Unexpected error in recommendation generation: {str(e)}', exc_info=True)
        flash('生成穿搭推荐失败，请稍后重试', 'error')
        return redirect(url_for('recommendation.index'))


@recommendation.route('/color-guide')
def color_guide():
    try:
        color_guide_data = RecommendationService.get_color_guide()
        return render_template('recommendation/color_guide.html', color_rules=color_guide_data.get('rules', {}))
    except Exception as e:
        logger.error(f'Failed to load color guide: {str(e)}', exc_info=True)
        flash('加载色彩指南失败', 'error')
        return render_template('recommendation/color_guide.html', color_rules={})


@recommendation.route('/api/weather')
def api_weather():
    city = request.args.get('city', None)
    
    try:
        weather_data = RecommendationService.get_weather_info(city)
        return jsonify(weather_data)
    except ExternalAPIException as e:
        logger.error(f'Weather API error: {e.message}')
        return jsonify({
            'error': '无法获取天气数据',
            'is_mock': True
        }), 503
    except Exception as e:
        logger.error(f'Unexpected error in weather API: {str(e)}', exc_info=True)
        return jsonify({'error': '获取天气数据失败'}), 500


@recommendation.route('/api/outfit-stats')
def api_outfit_stats():
    try:
        stats = RecommendationService.get_outfit_statistics()
        return jsonify(stats)
    except Exception as e:
        logger.error(f'Failed to get outfit statistics: {str(e)}', exc_info=True)
        return jsonify({'error': '获取统计数据失败'}), 500


@recommendation.route('/api/clothes-for-occasion')
def api_clothes_for_occasion():
    occasion = request.args.get('occasion', '日常')
    
    try:
        clothes = RecommendationService.get_clothes_for_occasion(occasion)
        return jsonify([c.to_dict() for c in clothes])
    except Exception as e:
        logger.error(f'Failed to get clothes for occasion: {str(e)}', exc_info=True)
        return jsonify({'error': '获取衣物列表失败'}), 500
