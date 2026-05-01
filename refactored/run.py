import os
import sys
import logging
from datetime import date

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def check_dependencies():
    missing = []
    optional = {}
    
    try:
        import flask
    except ImportError:
        missing.append('Flask')
    
    try:
        from PIL import Image
    except ImportError:
        missing.append('Pillow')
    
    try:
        import requests
    except ImportError:
        missing.append('requests')
    
    try:
        import numpy
    except ImportError:
        missing.append('numpy')
    
    try:
        import flask_sqlalchemy
    except ImportError:
        optional['Flask-SQLAlchemy'] = '使用原生SQLite作为备用方案'
    
    return missing, optional


def print_dependency_status(missing, optional):
    print("=" * 60)
    print("     智能衣橱 - 依赖检查")
    print("=" * 60)
    
    if missing:
        print("\n❌ 缺少必需依赖:")
        for dep in missing:
            print(f"   - {dep}")
        print("\n请运行: pip install -r requirements.txt")
        return False
    
    print("\n✅ 核心依赖已安装")
    
    if optional:
        print("\n⚠️  可选依赖未安装 (但有备用方案):")
        for dep, reason in optional.items():
            print(f"   - {dep}: {reason}")
    
    return True


def run_modular_app():
    from app import create_app
    from config import get_config
    
    config = get_config()
    app = create_app(config_class=type(config))
    
    print(f"\n🌐 应用配置:")
    print(f"   - 环境: {'开发' if config.DEBUG else '生产'}")
    print(f"   - 数据库: {config.SQLALCHEMY_DATABASE_URI}")
    print(f"   - 上传目录: {config.UPLOAD_FOLDER}")
    print(f"   - 天气API: {'已配置' if config.WEATHER_API_KEY else '使用模拟数据'}")
    
    print("\n=" * 60)
    print("     智能衣橱应用启动中...")
    print("=" * 60)
    print(f"应用已启动，请在浏览器中打开:")
    print(f"  http://localhost:{config.PORT}")
    print("=" * 60)
    print("功能说明:")
    print("  - 首页: 查看天气和衣橱概览")
    print("  - 衣橱管理: 添加、查看、编辑、删除衣物")
    print("  - 穿搭推荐: 根据天气和场合获取穿搭建议")
    print("  - 穿搭日历: 规划和记录每日穿搭")
    print("=" * 60)
    
    app.run(debug=config.DEBUG, host=config.HOST, port=config.PORT)


def run_fallback_app():
    import sqlite3
    from datetime import datetime, date, timedelta
    from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, g
    from werkzeug.utils import secure_filename
    
    try:
        from app_simple.image_recognition import recognize_clothing
        from app_simple.weather import get_weather
        from app_simple.recommendation_engine import RecommendationEngine
    except ImportError:
        sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
        from app_simple.image_recognition import recognize_clothing
        from app_simple.weather import get_weather
        from app_simple.recommendation_engine import RecommendationEngine
    
    basedir = os.path.dirname(__file__)
    DATABASE = os.path.join(basedir, 'wardrobe.db')
    UPLOAD_FOLDER = os.path.join(basedir, 'static', 'uploads')
    TEMPLATE_FOLDER = os.path.join(basedir, 'app', 'templates')
    STATIC_FOLDER = os.path.join(basedir, 'app', 'static')
    
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    SECRET_KEY = os.environ.get('SECRET_KEY', 'smart-wardrobe-fallback-key-2024')
    
    app = Flask(__name__, template_folder=TEMPLATE_FOLDER, static_folder=STATIC_FOLDER)
    app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
    app.config['SECRET_KEY'] = SECRET_KEY
    
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    
    def get_db():
        db = getattr(g, '_database', None)
        if db is None:
            db = g._database = sqlite3.connect(DATABASE)
            db.row_factory = sqlite3.Row
        return db
    
    @app.teardown_appcontext
    def close_connection(exception):
        db = getattr(g, '_database', None)
        if db is not None:
            db.close()
    
    def init_db():
        with app.app_context():
            db = get_db()
            cursor = db.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS clothing (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    type TEXT NOT NULL,
                    color TEXT NOT NULL,
                    style TEXT DEFAULT '休闲',
                    season TEXT DEFAULT '四季',
                    occasion TEXT DEFAULT '日常',
                    image_path TEXT,
                    is_favorite INTEGER DEFAULT 0,
                    is_used INTEGER DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS outfit_calendar (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL UNIQUE,
                    description TEXT,
                    clothes_ids TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            cursor.execute('SELECT COUNT(*) FROM clothing')
            if cursor.fetchone()[0] == 0:
                sample_clothes = [
                    ('白色T恤', 'T恤', '白色', '休闲', '夏季', '日常', None, 0, 1),
                    ('蓝色牛仔裤', '牛仔裤', '蓝色', '休闲', '四季', '日常', None, 0, 1),
                    ('黑色西装外套', '西装', '黑色', '商务', '春秋', '工作', None, 1, 1),
                    ('白色衬衫', '衬衫', '白色', '商务', '四季', '工作', None, 0, 1),
                    ('红色连衣裙', '连衣裙', '红色', '优雅', '夏季', '约会', None, 1, 1),
                    ('灰色卫衣', '卫衣', '灰色', '休闲', '春秋', '日常', None, 0, 1),
                    ('黑色运动鞋', '运动鞋', '黑色', '运动', '四季', '运动', None, 0, 1),
                    ('卡其色休闲裤', '裤子', '卡其色', '休闲', '春秋', '日常', None, 0, 1),
                    ('蓝色衬衫', '衬衫', '蓝色', '商务', '四季', '工作', None, 0, 1),
                    ('黑色西装裤', '裤子', '黑色', '商务', '四季', '工作', None, 0, 1),
                ]
                cursor.executemany('''
                    INSERT INTO clothing (name, type, color, style, season, occasion, image_path, is_favorite, is_used)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', sample_clothes)
            
            db.commit()
    
    def row_to_dict(row):
        return {key: row[key] for key in row.keys()}
    
    def allowed_file(filename):
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
    
    @app.route('/', endpoint='main.index')
    def index():
        return render_template('index.html')
    
    @app.route('/weather', endpoint='main.weather')
    def weather():
        weather_data = get_weather('Beijing')
        return jsonify(weather_data)
    
    @app.route('/clothes', endpoint='clothes.list')
    def clothes_list():
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT * FROM clothing ORDER BY created_at DESC')
        clothes = [row_to_dict(row) for row in cursor.fetchall()]
        return render_template('clothes/list.html', clothes=clothes)
    
    @app.route('/clothes/add', methods=['GET', 'POST'], endpoint='clothes.add')
    def clothes_add():
        if request.method == 'POST':
            name = request.form.get('name', '未命名')
            clothing_type = request.form.get('type', 'T恤')
            color = request.form.get('color', '白色')
            style = request.form.get('style', '休闲')
            season = request.form.get('season', '四季')
            occasion = request.form.get('occasion', '日常')
            is_favorite = 1 if request.form.get('is_favorite') else 0
            
            image_path = None
            
            if 'image' in request.files:
                file = request.files['image']
                if file and file.filename != '' and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    filename = f"{timestamp}_{filename}"
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                    image_path = f'uploads/{filename}'
            
            db = get_db()
            cursor = db.cursor()
            cursor.execute('''
                INSERT INTO clothing (name, type, color, style, season, occasion, image_path, is_favorite)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (name, clothing_type, color, style, season, occasion, image_path, is_favorite))
            db.commit()
            
            flash('衣物添加成功！')
            return redirect(url_for('clothes.list'))
        
        return render_template('clothes/add.html')
    
    @app.route('/clothes/<int:id>', endpoint='clothes.detail')
    def clothes_detail(id):
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT * FROM clothing WHERE id = ?', (id,))
        row = cursor.fetchone()
        if row is None:
            flash('衣物不存在')
            return redirect(url_for('clothes.list'))
        
        clothing = row_to_dict(row)
        return render_template('clothes/detail.html', clothing=clothing)
    
    @app.route('/clothes/<int:id>/edit', methods=['GET', 'POST'], endpoint='clothes.edit')
    def clothes_edit(id):
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT * FROM clothing WHERE id = ?', (id,))
        row = cursor.fetchone()
        if row is None:
            flash('衣物不存在')
            return redirect(url_for('clothes.list'))
        
        clothing = row_to_dict(row)
        
        if request.method == 'POST':
            name = request.form.get('name', clothing['name'])
            clothing_type = request.form.get('type', clothing['type'])
            color = request.form.get('color', clothing['color'])
            style = request.form.get('style', clothing['style'])
            season = request.form.get('season', clothing['season'])
            occasion = request.form.get('occasion', clothing['occasion'])
            is_favorite = 1 if request.form.get('is_favorite') else 0
            is_used = 1 if request.form.get('is_used') else 0
            
            cursor.execute('''
                UPDATE clothing 
                SET name = ?, type = ?, color = ?, style = ?, season = ?, occasion = ?, 
                    is_favorite = ?, is_used = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (name, clothing_type, color, style, season, occasion, is_favorite, is_used, id))
            db.commit()
            
            flash('衣物信息更新成功！')
            return redirect(url_for('clothes.detail', id=id))
        
        return render_template('clothes/edit.html', clothing=clothing)
    
    @app.route('/clothes/<int:id>/delete', methods=['POST'], endpoint='clothes.delete')
    def clothes_delete(id):
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT image_path FROM clothing WHERE id = ?', (id,))
        row = cursor.fetchone()
        
        if row and row['image_path']:
            filepath = os.path.join('static', row['image_path'])
            if os.path.exists(filepath):
                os.remove(filepath)
        
        cursor.execute('DELETE FROM clothing WHERE id = ?', (id,))
        db.commit()
        
        flash('衣物已删除！')
        return redirect(url_for('clothes.list'))
    
    @app.route('/clothes/stats', endpoint='clothes.stats')
    def clothes_stats():
        db = get_db()
        cursor = db.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM clothing')
        total = cursor.fetchone()[0]
        
        cursor.execute('SELECT type, COUNT(*) FROM clothing GROUP BY type')
        by_type = cursor.fetchall()
        
        cursor.execute('SELECT color, COUNT(*) FROM clothing GROUP BY color')
        by_color = cursor.fetchall()
        
        cursor.execute('SELECT style, COUNT(*) FROM clothing GROUP BY style')
        by_style = cursor.fetchall()
        
        cursor.execute('SELECT COUNT(*) FROM clothing WHERE is_favorite = 1')
        favorites = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM clothing WHERE is_used = 1')
        used = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM clothing WHERE is_used = 0')
        unused = cursor.fetchone()[0]
        
        stats = {
            'total': total,
            'by_type': list(by_type),
            'by_color': list(by_color),
            'by_style': list(by_style),
            'favorites': favorites,
            'used': used,
            'unused': unused
        }
        
        return render_template('clothes/stats.html', stats=stats)
    
    @app.route('/clothes/api/recognize', methods=['POST'])
    def api_recognize():
        if 'image' not in request.files:
            return jsonify({'error': '没有选择文件'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': '没有选择文件'}), 400
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"temp_{timestamp}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            try:
                recognition_result = recognize_clothing(filepath)
                if os.path.exists(filepath):
                    os.remove(filepath)
                return jsonify(recognition_result)
            except Exception as e:
                if os.path.exists(filepath):
                    os.remove(filepath)
                return jsonify({'error': str(e)}), 500
        
        return jsonify({'error': '文件类型不允许'}), 400
    
    @app.route('/recommendation', endpoint='recommendation.index')
    def recommendation_index():
        return render_template('recommendation/index.html')
    
    @app.route('/recommendation/generate', endpoint='recommendation.generate')
    def recommendation_generate():
        city = request.args.get('city', 'Beijing')
        occasion = request.args.get('occasion', '日常')
        
        weather_data = get_weather(city)
        
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT * FROM clothing WHERE is_used = 1')
        clothes_data = [row_to_dict(row) for row in cursor.fetchall()]
        
        engine = RecommendationEngine(clothes_data if clothes_data else None)
        outfits = engine.generate_outfits(
            weather_data=weather_data,
            occasion=occasion,
            num_outfits=3
        )
        
        return render_template('recommendation/result.html',
                              outfits=outfits,
                              weather=weather_data,
                              occasion=occasion)
    
    @app.route('/recommendation/color-guide', endpoint='recommendation.color_guide')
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
    
    @app.route('/calendar', endpoint='calendar.index')
    def calendar_index():
        today = date.today()
        year = request.args.get('year', today.year, type=int)
        month = request.args.get('month', today.month, type=int)
        
        first_day = date(year, month, 1)
        last_day = date(year, month + 1, 1) if month < 12 else date(year + 1, 1, 1)
        last_day = last_day.replace(day=1) - timedelta(days=1)
        
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            SELECT * FROM outfit_calendar 
            WHERE date >= ? AND date <= ?
        ''', (first_day.isoformat(), last_day.isoformat()))
        
        outfits = {}
        for row in cursor.fetchall():
            outfit_date = date.fromisoformat(row['date'])
            outfits[outfit_date.day] = type('obj', (object,), {
                'id': row['id'],
                'date': outfit_date,
                'description': row['description']
            })()
        
        prev_month = month - 1 if month > 1 else 12
        prev_year = year if month > 1 else year - 1
        next_month = month + 1 if month < 12 else 1
        next_year = year if month < 12 else year + 1
        
        calendar_data = {
            'year': year,
            'month': month,
            'today': today,
            'first_day': first_day,
            'last_day': last_day,
            'outfits': outfits,
            'prev_month': prev_month,
            'prev_year': prev_year,
            'next_month': next_month,
            'next_year': next_year
        }
        
        return render_template('calendar/index.html', calendar=calendar_data)
    
    @app.route('/calendar/add', methods=['GET', 'POST'], endpoint='calendar.add')
    def calendar_add():
        if request.method == 'POST':
            outfit_date = request.form.get('date')
            description = request.form.get('description', '')
            clothes = request.form.getlist('clothes')
            clothes_ids = ','.join(clothes) if clothes else ''
            
            db = get_db()
            cursor = db.cursor()
            
            try:
                cursor.execute('''
                    INSERT INTO outfit_calendar (date, description, clothes_ids)
                    VALUES (?, ?, ?)
                ''', (outfit_date, description, clothes_ids))
                db.commit()
                flash('穿搭记录添加成功！')
            except sqlite3.IntegrityError:
                cursor.execute('''
                    UPDATE outfit_calendar 
                    SET description = ?, clothes_ids = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE date = ?
                ''', (description, clothes_ids, outfit_date))
                db.commit()
                flash('穿搭记录已更新！')
            
            outfit_date_obj = date.fromisoformat(outfit_date)
            return redirect(url_for('calendar.index', year=outfit_date_obj.year, month=outfit_date_obj.month))
        
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT * FROM clothing WHERE is_used = 1')
        clothes = [row_to_dict(row) for row in cursor.fetchall()]
        
        selected_date = request.args.get('date', date.today().strftime('%Y-%m-%d'))
        
        return render_template('calendar/add.html', clothes=clothes, selected_date=selected_date)
    
    @app.route('/calendar/<int:id>', endpoint='calendar.detail')
    def calendar_detail(id):
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT * FROM outfit_calendar WHERE id = ?', (id,))
        row = cursor.fetchone()
        
        if row is None:
            flash('穿搭记录不存在')
            return redirect(url_for('calendar.index'))
        
        outfit_data = row_to_dict(row)
        
        outfit = type('obj', (object,), {
            'id': outfit_data['id'],
            'date': date.fromisoformat(outfit_data['date']),
            'description': outfit_data['description'],
            'clothes_ids': outfit_data['clothes_ids'],
            'created_at': datetime.strptime(outfit_data['created_at'], '%Y-%m-%d %H:%M:%S') if outfit_data['created_at'] else None,
            'updated_at': datetime.strptime(outfit_data['updated_at'], '%Y-%m-%d %H:%M:%S') if outfit_data['updated_at'] else None
        })()
        
        selected_clothes = []
        if outfit.clothes_ids:
            clothes_ids = [int(cid) for cid in outfit.clothes_ids.split(',') if cid]
            if clothes_ids:
                placeholders = ','.join('?' for _ in clothes_ids)
                cursor.execute(f'SELECT * FROM clothing WHERE id IN ({placeholders})', clothes_ids)
                selected_clothes = [row_to_dict(r) for r in cursor.fetchall()]
        
        return render_template('calendar/detail.html', outfit=outfit, clothes=selected_clothes)
    
    @app.route('/calendar/<int:id>/edit', methods=['GET', 'POST'], endpoint='calendar.edit')
    def calendar_edit(id):
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT * FROM outfit_calendar WHERE id = ?', (id,))
        row = cursor.fetchone()
        
        if row is None:
            flash('穿搭记录不存在')
            return redirect(url_for('calendar.index'))
        
        outfit_data = row_to_dict(row)
        
        outfit = type('obj', (object,), {
            'id': outfit_data['id'],
            'date': date.fromisoformat(outfit_data['date']),
            'description': outfit_data['description'],
            'clothes_ids': outfit_data['clothes_ids'],
            'created_at': datetime.strptime(outfit_data['created_at'], '%Y-%m-%d %H:%M:%S') if outfit_data['created_at'] else None,
            'updated_at': datetime.strptime(outfit_data['updated_at'], '%Y-%m-%d %H:%M:%S') if outfit_data['updated_at'] else None
        })()
        
        cursor.execute('SELECT * FROM clothing WHERE is_used = 1')
        clothes = [row_to_dict(r) for r in cursor.fetchall()]
        
        selected_clothes = []
        if outfit.clothes_ids:
            selected_clothes = [int(cid) for cid in outfit.clothes_ids.split(',') if cid]
        
        if request.method == 'POST':
            outfit_date = request.form.get('date')
            description = request.form.get('description', '')
            clothes_list = request.form.getlist('clothes')
            clothes_ids = ','.join(clothes_list) if clothes_list else ''
            
            cursor.execute('''
                UPDATE outfit_calendar 
                SET date = ?, description = ?, clothes_ids = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (outfit_date, description, clothes_ids, id))
            db.commit()
            
            flash('穿搭记录更新成功！')
            return redirect(url_for('calendar.detail', id=id))
        
        return render_template('calendar/edit.html', outfit=outfit, clothes=clothes, selected_clothes=selected_clothes)
    
    @app.route('/calendar/<int:id>/delete', methods=['POST'], endpoint='calendar.delete')
    def calendar_delete(id):
        db = get_db()
        cursor = db.cursor()
        
        cursor.execute('SELECT date FROM outfit_calendar WHERE id = ?', (id,))
        row = cursor.fetchone()
        
        if row:
            outfit_date = date.fromisoformat(row['date'])
            year = outfit_date.year
            month = outfit_date.month
            
            cursor.execute('DELETE FROM outfit_calendar WHERE id = ?', (id,))
            db.commit()
            
            flash('穿搭记录已删除！')
            return redirect(url_for('calendar.index', year=year, month=month))
        
        flash('穿搭记录不存在')
        return redirect(url_for('calendar.index'))
    
    init_db()
    
    print("\n=" * 60)
    print("     智能衣橱应用 (备用模式 - 原生SQLite)")
    print("=" * 60)
    print("注意: Flask-SQLAlchemy 未安装，使用原生SQLite作为备用方案")
    print(f"数据库位置: {DATABASE}")
    print(f"上传目录: {UPLOAD_FOLDER}")
    print("=" * 60)
    print("应用已启动，请在浏览器中打开:")
    print("  http://localhost:5000")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    missing, optional = check_dependencies()
    
    if not print_dependency_status(missing, optional):
        sys.exit(1)
    
    if 'Flask-SQLAlchemy' in optional:
        print("\n🔄 由于 Flask-SQLAlchemy 未安装，将使用备用模式运行...")
        run_fallback_app()
    else:
        run_modular_app()
