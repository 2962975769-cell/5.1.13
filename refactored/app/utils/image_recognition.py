from PIL import Image
import numpy as np
from collections import Counter
import os
from typing import Dict, Any, List, Optional, Tuple

from app.utils.exceptions import ImageProcessingException


RGB_COLOR_MAP: Dict[Tuple[int, int, int], str] = {
    (255, 255, 255): '白色',
    (0, 0, 0): '黑色',
    (128, 128, 128): '灰色',
    (192, 192, 192): '银色',
    (255, 215, 0): '金色',
    (255, 0, 0): '红色',
    (255, 192, 203): '粉色',
    (255, 165, 0): '橙色',
    (255, 255, 0): '黄色',
    (0, 128, 0): '绿色',
    (0, 255, 255): '青色',
    (0, 0, 255): '蓝色',
    (128, 0, 128): '紫色',
    (165, 42, 42): '棕色',
    (194, 178, 128): '卡其色',
    (210, 180, 140): '驼色',
    (245, 245, 220): '米色',
}


def rgb_to_hsv(r: int, g: int, b: int) -> Tuple[float, float, float]:
    r, g, b = r / 255.0, g / 255.0, b / 255.0
    max_val = max(r, g, b)
    min_val = min(r, g, b)
    delta = max_val - min_val
    
    v = max_val
    
    if max_val == 0:
        s = 0
    else:
        s = delta / max_val
    
    if delta == 0:
        h = 0
    elif max_val == r:
        h = ((g - b) / delta) % 6
    elif max_val == g:
        h = (b - r) / delta + 2
    else:
        h = (r - g) / delta + 4
    
    h = h * 60
    if h < 0:
        h += 360
    
    return h, s, v


def get_color_name(r: int, g: int, b: int) -> str:
    h, s, v = rgb_to_hsv(r, g, b)
    
    if s < 0.1:
        if v > 0.9:
            return '白色'
        elif v > 0.7:
            return '银色'
        elif v > 0.4:
            return '灰色'
        else:
            return '黑色'
    
    if h < 15 or h > 345:
        if v < 0.6:
            return '棕色'
        return '红色'
    elif h < 35:
        if s < 0.5 and v > 0.6:
            return '卡其色'
        return '橙色'
    elif h < 60:
        if s < 0.4 and v > 0.7:
            return '米色'
        return '黄色'
    elif h < 85:
        return '绿色'
    elif h < 140:
        return '青色'
    elif h < 200:
        if s < 0.4 and v > 0.7:
            return '银色'
        return '蓝色'
    elif h < 280:
        return '紫色'
    elif h < 320:
        return '粉色'
    else:
        return '红色'


def get_dominant_color(image_path: str, num_colors: int = 5) -> Dict[str, Any]:
    try:
        img = Image.open(image_path)
        img = img.convert('RGB')
        img = img.resize((100, 100))
        
        pixels = list(img.getdata())
        
        color_names = [get_color_name(r, g, b) for r, g, b in pixels]
        color_counter = Counter(color_names)
        
        most_common = color_counter.most_common(num_colors)
        
        return {
            'dominant_color': most_common[0][0] if most_common else '未知',
            'colors': [{'name': color, 'count': count} for color, count in most_common]
        }
    except Exception as e:
        raise ImageProcessingException(
            message=f'Failed to analyze image colors: {str(e)}',
            details={'image_path': image_path}
        )


def estimate_style_by_color(dominant_color: str) -> str:
    style_map: Dict[str, str] = {
        '黑色': '商务',
        '白色': '优雅',
        '灰色': '商务',
        '蓝色': '商务',
        '棕色': '复古',
        '卡其色': '休闲',
        '驼色': '优雅',
        '红色': '优雅',
        '粉色': '约会',
        '绿色': '休闲',
        '黄色': '街头',
        '紫色': '优雅',
        '橙色': '运动',
        '米色': '文艺',
        '银色': '街头',
        '金色': '优雅'
    }
    return style_map.get(dominant_color, '休闲')


def estimate_season_by_color(dominant_color: str) -> str:
    season_map: Dict[str, str] = {
        '白色': '四季',
        '黑色': '四季',
        '灰色': '四季',
        '蓝色': '四季',
        '棕色': '秋季',
        '卡其色': '春秋',
        '驼色': '秋季',
        '红色': '冬季',
        '粉色': '春季',
        '绿色': '夏季',
        '黄色': '夏季',
        '紫色': '冬季',
        '橙色': '夏季',
        '米色': '春季',
        '银色': '冬季',
        '金色': '冬季'
    }
    return season_map.get(dominant_color, '四季')


def analyze_image_features(image_path: str) -> Dict[str, Any]:
    try:
        img = Image.open(image_path)
        img = img.convert('RGB')
        
        width, height = img.size
        aspect_ratio = width / height
        
        img_resized = img.resize((10, 10))
        pixels = list(img_resized.getdata())
        
        brightness_values = [(r + g + b) / 3 for r, g, b in pixels]
        avg_brightness = sum(brightness_values) / len(brightness_values)
        
        brightness_std = (sum((b - avg_brightness) ** 2 for b in brightness_values) / len(brightness_values)) ** 0.5
        
        return {
            'aspect_ratio': aspect_ratio,
            'average_brightness': avg_brightness,
            'brightness_std': brightness_std,
            'width': width,
            'height': height
        }
    except Exception as e:
        raise ImageProcessingException(
            message=f'Failed to analyze image features: {str(e)}',
            details={'image_path': image_path}
        )


def infer_clothing_type(features: Dict[str, Any], dominant_color: str) -> str:
    aspect_ratio = features.get('aspect_ratio', 1.0)
    avg_brightness = features.get('average_brightness', 128)
    brightness_std = features.get('brightness_std', 0)
    
    if aspect_ratio < 0.6:
        return '连衣裙'
    elif aspect_ratio < 0.8:
        if avg_brightness > 150:
            return '裙子'
        return '裤子'
    elif aspect_ratio < 1.2:
        if brightness_std > 40:
            return '外套'
        if dominant_color in ['白色', '蓝色', '灰色']:
            return '衬衫'
        return 'T恤'
    elif aspect_ratio < 1.5:
        if brightness_std > 50:
            return '夹克'
        return '卫衣'
    else:
        if avg_brightness < 100:
            return '鞋子'
        return '包包'


def recognize_clothing(image_path: str) -> Dict[str, Any]:
    color_result = get_dominant_color(image_path)
    features = analyze_image_features(image_path)
    
    dominant_color = color_result.get('dominant_color', '未知')
    
    clothing_type = infer_clothing_type(features, dominant_color)
    style = estimate_style_by_color(dominant_color)
    season = estimate_season_by_color(dominant_color)
    
    return {
        'type': clothing_type,
        'color': dominant_color,
        'style': style,
        'season': season,
        'colors': color_result.get('colors', []),
        'features': features
    }
