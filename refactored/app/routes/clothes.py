import os
import logging
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from werkzeug.utils import secure_filename

from app import db
from app.models import Clothing
from app.services.clothing_service import ClothingService
from app.utils.exceptions import (
    NotFoundException, ValidationException,
    FileUploadException, ImageProcessingException
)

logger = logging.getLogger(__name__)

clothes = Blueprint('clothes', __name__)


@clothes.route('/')
def list():
    try:
        clothes_list = ClothingService.get_all_clothes()
        return render_template('clothes/list.html', clothes=clothes_list)
    except Exception as e:
        logger.error(f'Failed to load clothes list: {str(e)}', exc_info=True)
        flash('加载衣物列表失败，请稍后重试', 'error')
        return render_template('clothes/list.html', clothes=[])


@clothes.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        try:
            data = {
                'name': request.form.get('name', '未命名'),
                'type': request.form.get('type', 'T恤'),
                'color': request.form.get('color', '白色'),
                'style': request.form.get('style', '休闲'),
                'season': request.form.get('season', '四季'),
                'occasion': request.form.get('occasion', '日常'),
                'is_favorite': bool(request.form.get('is_favorite')),
            }
            
            image_file = request.files.get('image')
            clothing = ClothingService.create_clothing(data, image_file)
            
            flash('衣物添加成功！', 'success')
            return redirect(url_for('clothes.detail', id=clothing.id))
            
        except ValidationException as e:
            logger.warning(f'Validation error in add clothing: {e.message}')
            flash(f'输入错误：{e.message}', 'error')
        except FileUploadException as e:
            logger.error(f'File upload error: {e.message}')
            flash(f'文件上传失败：{e.message}', 'error')
        except Exception as e:
            logger.error(f'Failed to add clothing: {str(e)}', exc_info=True)
            flash('添加衣物失败，请稍后重试', 'error')
    
    return render_template('clothes/add.html')


@clothes.route('/<int:id>')
def detail(id):
    try:
        clothing = ClothingService.get_clothing_by_id(id)
        return render_template('clothes/detail.html', clothing=clothing.to_dict())
    except NotFoundException as e:
        logger.warning(f'Clothing not found: {id}')
        flash('衣物不存在', 'error')
        return redirect(url_for('clothes.list'))
    except Exception as e:
        logger.error(f'Failed to load clothing detail: {str(e)}', exc_info=True)
        flash('加载衣物详情失败', 'error')
        return redirect(url_for('clothes.list'))


@clothes.route('/<int:id>/edit', methods=['GET', 'POST'])
def edit(id):
    try:
        clothing = ClothingService.get_clothing_by_id(id)
    except NotFoundException as e:
        flash('衣物不存在', 'error')
        return redirect(url_for('clothes.list'))
    
    if request.method == 'POST':
        try:
            data = {
                'name': request.form.get('name'),
                'type': request.form.get('type'),
                'color': request.form.get('color'),
                'style': request.form.get('style'),
                'season': request.form.get('season'),
                'occasion': request.form.get('occasion'),
                'is_favorite': bool(request.form.get('is_favorite')),
                'is_used': bool(request.form.get('is_used')),
            }
            
            image_file = request.files.get('image')
            clothing = ClothingService.update_clothing(id, data, image_file)
            
            flash('衣物信息更新成功！', 'success')
            return redirect(url_for('clothes.detail', id=id))
            
        except ValidationException as e:
            logger.warning(f'Validation error in edit clothing: {e.message}')
            flash(f'输入错误：{e.message}', 'error')
        except Exception as e:
            logger.error(f'Failed to edit clothing: {str(e)}', exc_info=True)
            flash('更新衣物失败，请稍后重试', 'error')
    
    return render_template('clothes/edit.html', clothing=clothing.to_dict())


@clothes.route('/<int:id>/delete', methods=['POST'])
def delete(id):
    try:
        ClothingService.delete_clothing(id)
        flash('衣物已删除！', 'success')
    except NotFoundException as e:
        flash('衣物不存在', 'error')
    except Exception as e:
        logger.error(f'Failed to delete clothing: {str(e)}', exc_info=True)
        flash('删除衣物失败，请稍后重试', 'error')
    
    return redirect(url_for('clothes.list'))


@clothes.route('/<int:id>/toggle-favorite', methods=['POST'])
def toggle_favorite(id):
    try:
        clothing = ClothingService.toggle_favorite(id)
        return jsonify({
            'success': True,
            'is_favorite': clothing.is_favorite,
            'message': '收藏状态已更新'
        })
    except NotFoundException as e:
        return jsonify({'success': False, 'error': '衣物不存在'}), 404
    except Exception as e:
        logger.error(f'Failed to toggle favorite: {str(e)}', exc_info=True)
        return jsonify({'success': False, 'error': '操作失败'}), 500


@clothes.route('/stats')
def stats():
    try:
        stats_data = ClothingService.get_statistics()
        return render_template('clothes/stats.html', stats=stats_data)
    except Exception as e:
        logger.error(f'Failed to load statistics: {str(e)}', exc_info=True)
        flash('加载统计数据失败', 'error')
        default_stats = {
            'total': 0,
            'by_type': [],
            'by_color': [],
            'by_style': [],
            'favorites': 0,
            'used': 0,
            'unused': 0
        }
        return render_template('clothes/stats.html', stats=default_stats)


@clothes.route('/api/recognize', methods=['POST'])
def api_recognize():
    if 'image' not in request.files:
        return jsonify({'error': '没有选择文件'}), 400
    
    file = request.files['image']
    if not file or file.filename == '':
        return jsonify({'error': '没有选择文件'}), 400
    
    try:
        result = ClothingService.recognize_clothing_from_image(file)
        return jsonify(result)
    except ImageProcessingException as e:
        logger.error(f'Image recognition error: {e.message}')
        return jsonify({'error': e.message}), 422
    except Exception as e:
        logger.error(f'Unexpected error in image recognition: {str(e)}', exc_info=True)
        return jsonify({'error': '图像识别失败'}), 500


@clothes.route('/api/filter')
def api_filter():
    try:
        criteria = {
            'clothing_type': request.args.get('type'),
            'color': request.args.get('color'),
            'style': request.args.get('style'),
            'season': request.args.get('season'),
            'occasion': request.args.get('occasion'),
            'is_favorite': request.args.get('is_favorite', type=bool),
        }
        
        filtered = ClothingService.get_clothes_by_criteria(**criteria)
        return jsonify([c.to_dict() for c in filtered])
    except Exception as e:
        logger.error(f'Failed to filter clothes: {str(e)}', exc_info=True)
        return jsonify({'error': '筛选失败'}), 500
