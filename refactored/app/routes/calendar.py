import logging
from datetime import date, datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app

from app import db
from app.models import OutfitCalendar, Clothing
from app.services.calendar_service import CalendarService
from app.utils.exceptions import (
    NotFoundException, ValidationException, DatabaseException
)

logger = logging.getLogger(__name__)

calendar = Blueprint('calendar', __name__)


@calendar.route('/')
def index():
    today = date.today()
    year = request.args.get('year', today.year, type=int)
    month = request.args.get('month', today.month, type=int)
    
    try:
        calendar_data = CalendarService.get_calendar_for_month(year, month)
        return render_template('calendar/index.html', calendar=calendar_data)
    except ValidationException as e:
        logger.warning(f'Invalid date in calendar: {e.message}')
        flash('日期无效', 'error')
        return redirect(url_for('calendar.index'))
    except Exception as e:
        logger.error(f'Failed to load calendar: {str(e)}', exc_info=True)
        flash('加载日历失败', 'error')
        return redirect(url_for('calendar.index'))


@calendar.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        try:
            outfit_date_str = request.form.get('date')
            if not outfit_date_str:
                raise ValidationException(message='请选择日期')
            
            outfit_date = datetime.strptime(outfit_date_str, '%Y-%m-%d').date()
            description = request.form.get('description', '')
            clothes_ids = request.form.getlist('clothes')
            
            clothes_ids_int = []
            for cid in clothes_ids:
                try:
                    clothes_ids_int.append(int(cid))
                except ValueError:
                    pass
            
            outfit = CalendarService.create_outfit(
                outfit_date=outfit_date,
                description=description,
                clothes_ids=clothes_ids_int
            )
            
            flash('穿搭记录添加成功！', 'success')
            return redirect(url_for('calendar.detail', id=outfit.id))
            
        except ValidationException as e:
            logger.warning(f'Validation error in add outfit: {e.message}')
            flash(f'输入错误：{e.message}', 'error')
        except Exception as e:
            logger.error(f'Failed to add outfit: {str(e)}', exc_info=True)
            flash('添加穿搭记录失败，请稍后重试', 'error')
    
    try:
        clothes = CalendarService.get_available_clothes()
        selected_date = request.args.get('date', date.today().strftime('%Y-%m-%d'))
        return render_template('calendar/add.html', clothes=clothes, selected_date=selected_date)
    except Exception as e:
        logger.error(f'Failed to load add outfit page: {str(e)}', exc_info=True)
        flash('加载页面失败', 'error')
        return redirect(url_for('calendar.index'))


@calendar.route('/<int:id>')
def detail(id):
    try:
        outfit = CalendarService.get_outfit_by_id(id)
        clothes = CalendarService.get_outfit_clothes(outfit)
        
        outfit_dict = outfit.to_dict()
        outfit_dict['date_obj'] = outfit.date
        
        return render_template('calendar/detail.html', outfit=outfit, clothes=clothes)
    except NotFoundException as e:
        logger.warning(f'Outfit not found: {id}')
        flash('穿搭记录不存在', 'error')
        return redirect(url_for('calendar.index'))
    except Exception as e:
        logger.error(f'Failed to load outfit detail: {str(e)}', exc_info=True)
        flash('加载穿搭详情失败', 'error')
        return redirect(url_for('calendar.index'))


@calendar.route('/<int:id>/edit', methods=['GET', 'POST'])
def edit(id):
    try:
        outfit = CalendarService.get_outfit_by_id(id)
    except NotFoundException as e:
        flash('穿搭记录不存在', 'error')
        return redirect(url_for('calendar.index'))
    
    if request.method == 'POST':
        try:
            outfit_date_str = request.form.get('date')
            outfit_date = None
            if outfit_date_str:
                outfit_date = datetime.strptime(outfit_date_str, '%Y-%m-%d').date()
            
            description = request.form.get('description', '')
            clothes_ids = request.form.getlist('clothes')
            
            clothes_ids_int = []
            for cid in clothes_ids:
                try:
                    clothes_ids_int.append(int(cid))
                except ValueError:
                    pass
            
            outfit = CalendarService.update_outfit(
                outfit_id=id,
                outfit_date=outfit_date,
                description=description,
                clothes_ids=clothes_ids_int
            )
            
            flash('穿搭记录更新成功！', 'success')
            return redirect(url_for('calendar.detail', id=id))
            
        except ValidationException as e:
            logger.warning(f'Validation error in edit outfit: {e.message}')
            flash(f'输入错误：{e.message}', 'error')
        except Exception as e:
            logger.error(f'Failed to edit outfit: {str(e)}', exc_info=True)
            flash('更新穿搭记录失败，请稍后重试', 'error')
    
    try:
        clothes = CalendarService.get_available_clothes()
        selected_clothes = []
        if outfit.clothes_ids:
            selected_clothes = [int(cid) for cid in outfit.clothes_ids.split(',') if cid.strip()]
        
        outfit_dict = outfit.to_dict()
        outfit_dict['date_obj'] = outfit.date
        
        return render_template(
            'calendar/edit.html',
            outfit=outfit,
            clothes=clothes,
            selected_clothes=selected_clothes
        )
    except Exception as e:
        logger.error(f'Failed to load edit outfit page: {str(e)}', exc_info=True)
        flash('加载页面失败', 'error')
        return redirect(url_for('calendar.detail', id=id))


@calendar.route('/<int:id>/delete', methods=['POST'])
def delete(id):
    try:
        outfit = CalendarService.get_outfit_by_id(id)
        outfit_date = outfit.date
        
        CalendarService.delete_outfit(id)
        
        flash('穿搭记录已删除！', 'success')
        return redirect(url_for('calendar.index', year=outfit_date.year, month=outfit_date.month))
    except NotFoundException as e:
        flash('穿搭记录不存在', 'error')
    except Exception as e:
        logger.error(f'Failed to delete outfit: {str(e)}', exc_info=True)
        flash('删除穿搭记录失败，请稍后重试', 'error')
    
    return redirect(url_for('calendar.index'))


@calendar.route('/api/date/<date_str>')
def api_get_by_date(date_str):
    try:
        outfit_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        outfit = CalendarService.get_outfit_by_date(outfit_date)
        
        if outfit:
            clothes = CalendarService.get_outfit_clothes(outfit)
            return jsonify({
                'outfit': outfit.to_dict(),
                'clothes': [c.to_dict() for c in clothes]
            })
        else:
            return jsonify({'outfit': None, 'clothes': []})
    except ValueError as e:
        return jsonify({'error': '无效的日期格式'}), 400
    except Exception as e:
        logger.error(f'Failed to get outfit by date: {str(e)}', exc_info=True)
        return jsonify({'error': '获取穿搭记录失败'}), 500


@calendar.route('/api/range')
def api_get_range():
    start_date_str = request.args.get('start')
    end_date_str = request.args.get('end')
    
    try:
        if not start_date_str or not end_date_str:
            raise ValidationException(message='请提供开始和结束日期')
        
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        
        outfits = CalendarService.get_outfits_for_date_range(start_date, end_date)
        
        return jsonify({
            'outfits': [
                {
                    **outfit.to_dict(),
                    'clothes': [c.to_dict() for c in CalendarService.get_outfit_clothes(outfit)]
                }
                for outfit in outfits
            ]
        })
    except ValidationException as e:
        return jsonify({'error': e.message}), 400
    except Exception as e:
        logger.error(f'Failed to get outfit range: {str(e)}', exc_info=True)
        return jsonify({'error': '获取穿搭记录失败'}), 500


@calendar.route('/api/stats')
def api_stats():
    try:
        stats = CalendarService.get_outfit_statistics()
        return jsonify(stats)
    except Exception as e:
        logger.error(f'Failed to get calendar statistics: {str(e)}', exc_info=True)
        return jsonify({'error': '获取统计数据失败'}), 500
