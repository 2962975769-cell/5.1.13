from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
import os
from werkzeug.utils import secure_filename
from app import db
from app.models import Clothing
from app.utils.image_recognition import recognize_clothing
from config import Config

clothes = Blueprint('clothes', __name__)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@clothes.route('/')
def list():
    clothes = Clothing.query.all()
    return render_template('clothes/list.html', clothes=clothes)

@clothes.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        if 'image' not in request.files:
            flash('没有选择文件')
            return redirect(request.url)
        
        file = request.files['image']
        if file.filename == '':
            flash('没有选择文件')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
            file.save(filepath)
            
            try:
                recognition_result = recognize_clothing(filepath)
                
                clothing = Clothing(
                    name=request.form.get('name', recognition_result.get('type', '未命名衣物')),
                    type=recognition_result.get('type', '其他'),
                    color=recognition_result.get('color', '未知'),
                    style=request.form.get('style', recognition_result.get('style', '休闲')),
                    season=request.form.get('season', '四季'),
                    occasion=request.form.get('occasion', '日常'),
                    image_path=f'uploads/{filename}',
                    is_favorite=request.form.get('is_favorite') == 'on'
                )
                
                db.session.add(clothing)
                db.session.commit()
                flash('衣物添加成功！')
                return redirect(url_for('clothes.list'))
            except Exception as e:
                db.session.rollback()
                flash(f'添加衣物失败: {str(e)}')
                return redirect(request.url)
    
    return render_template('clothes/add.html')

@clothes.route('/<int:id>')
def detail(id):
    clothing = Clothing.query.get_or_404(id)
    return render_template('clothes/detail.html', clothing=clothing)

@clothes.route('/<int:id>/edit', methods=['GET', 'POST'])
def edit(id):
    clothing = Clothing.query.get_or_404(id)
    
    if request.method == 'POST':
        clothing.name = request.form.get('name')
        clothing.type = request.form.get('type')
        clothing.color = request.form.get('color')
        clothing.style = request.form.get('style')
        clothing.season = request.form.get('season')
        clothing.occasion = request.form.get('occasion')
        clothing.is_favorite = request.form.get('is_favorite') == 'on'
        clothing.is_used = request.form.get('is_used') == 'on'
        
        db.session.commit()
        flash('衣物信息更新成功！')
        return redirect(url_for('clothes.detail', id=clothing.id))
    
    return render_template('clothes/edit.html', clothing=clothing)

@clothes.route('/<int:id>/delete', methods=['POST'])
def delete(id):
    clothing = Clothing.query.get_or_404(id)
    
    if clothing.image_path:
        filepath = os.path.join('static', clothing.image_path)
        if os.path.exists(filepath):
            os.remove(filepath)
    
    db.session.delete(clothing)
    db.session.commit()
    flash('衣物已删除！')
    return redirect(url_for('clothes.list'))

@clothes.route('/stats')
def stats():
    from sqlalchemy import func
    
    stats_data = {
        'total': Clothing.query.count(),
        'by_type': db.session.query(Clothing.type, func.count(Clothing.id)).group_by(Clothing.type).all(),
        'by_color': db.session.query(Clothing.color, func.count(Clothing.id)).group_by(Clothing.color).all(),
        'by_style': db.session.query(Clothing.style, func.count(Clothing.id)).group_by(Clothing.style).all(),
        'favorites': Clothing.query.filter_by(is_favorite=True).count(),
        'used': Clothing.query.filter_by(is_used=True).count(),
        'unused': Clothing.query.filter_by(is_used=False).count()
    }
    
    return render_template('clothes/stats.html', stats=stats_data)

@clothes.route('/api/recognize', methods=['POST'])
def api_recognize():
    if 'image' not in request.files:
        return jsonify({'error': '没有选择文件'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': '没有选择文件'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        try:
            recognition_result = recognize_clothing(filepath)
            os.remove(filepath)
            return jsonify(recognition_result)
        except Exception as e:
            if os.path.exists(filepath):
                os.remove(filepath)
            return jsonify({'error': str(e)}), 500
    
    return jsonify({'error': '文件类型不允许'}), 400
