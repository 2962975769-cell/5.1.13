import os
import sqlite3
from datetime import datetime, date
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from werkzeug.utils import secure_filename
from flask import g

from app.utils.image_recognition import recognize_clothing
from app.utils.weather import get_weather
from app.utils.recommendation_engine import RecommendationEngine

DATABASE = os.path.join(os.path.dirname(__file__), 'wardrobe_simple.db')
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
SECRET_KEY = 'smart-wardrobe-simple-key'

app = Flask(__name__)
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

class MockClothing:
    def __init__(self, data):
        self.id = data['id']
        self.name = data['name']
        self.type = data['type']
        self.color = data['color']
        self.style = data['style']
        self.season = data['season']
        self.occasion = data['occasion']
        self.image_path = data['image_path']
        self.is_favorite = bool(data['is_favorite'])
        self.is_used = bool(data['is_used'])
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'color': self.color,
            'style': self.style,
            'season': self.season,
            'occasion': self.occasion,
            'image_path': self.image_path,
            'is_favorite': self.is_favorite,
            'is_used': self.is_used
        }

class SimpleRecommendationEngine(RecommendationEngine):
    def _load_clothes(self):
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT * FROM clothing WHERE is_used = 1')
        rows = cursor.fetchall()
        return [MockClothing(row_to_dict(row)) for row in rows]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/weather')
def weather():
    weather_data = get_weather('Beijing')
    return jsonify(weather_data)

@app.route('/clothes')
def clothes_list():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM clothing ORDER BY created_at DESC')
    clothes = [row_to_dict(row) for row in cursor.fetchall()]
    return render_template('clothes/list.html', clothes=clothes)

@app.route('/clothes/add', methods=['GET', 'POST'])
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
        return redirect(url_for('clothes_list'))
    
    return render_template('clothes/add.html')

@app.route('/clothes/<int:id>')
def clothes_detail(id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM clothing WHERE id = ?', (id,))
    row = cursor.fetchone()
    if row is None:
        flash('衣物不存在')
        return redirect(url_for('clothes_list'))
    
    clothing = row_to_dict(row)
    return render_template('clothes/detail.html', clothing=clothing)

@app.route('/clothes/<int:id>/edit', methods=['GET', 'POST'])
def clothes_edit(id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM clothing WHERE id = ?', (id,))
    row = cursor.fetchone()
    if row is None:
        flash('衣物不存在')
        return redirect(url_for('clothes_list'))
    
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
        return redirect(url_for('clothes_detail', id=id))
    
    return render_template('clothes/edit.html', clothing=clothing)

@app.route('/clothes/<int:id>/delete', methods=['POST'])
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
    return redirect(url_for('clothes_list'))

@app.route('/clothes/stats')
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

@app.route('/recommendation')
def recommendation_index():
    return render_template('recommendation/index.html')

@app.route('/recommendation/generate')
def recommendation_generate():
    city = request.args.get('city', 'Beijing')
    occasion = request.args.get('occasion', '日常')
    
    weather_data = get_weather(city)
    
    engine = SimpleRecommendationEngine()
    outfits = engine.generate_outfits(
        weather_data=weather_data,
        occasion=occasion,
        num_outfits=3
    )
    
    return render_template('recommendation/result.html',
                          outfits=outfits,
                          weather=weather_data,
                          occasion=occasion)

@app.route('/recommendation/color-guide')
def color_guide():
    from app.utils.recommendation_engine import COLOR_COMPLEMENTARY, COLOR_SIMILAR, COLOR_NEUTRAL
    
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

@app.route('/calendar')
def calendar_index():
    today = date.today()
    year = request.args.get('year', today.year, type=int)
    month = request.args.get('month', today.month, type=int)
    
    import calendar
    first_day = date(year, month, 1)
    last_day = date(year, month + 1, 1) if month < 12 else date(year + 1, 1, 1)
    last_day = last_day.replace(day=1) - __import__('datetime').timedelta(days=1)
    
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

@app.route('/calendar/add', methods=['GET', 'POST'])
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
        return redirect(url_for('calendar_index', year=outfit_date_obj.year, month=outfit_date_obj.month))
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM clothing WHERE is_used = 1')
    clothes = [row_to_dict(row) for row in cursor.fetchall()]
    
    selected_date = request.args.get('date', date.today().strftime('%Y-%m-%d'))
    
    return render_template('calendar/add.html', clothes=clothes, selected_date=selected_date)

if __name__ == '__main__':
    init_db()
    print("Starting Smart Wardrobe Application...")
    print("Database initialized with sample data.")
    print("Open http://localhost:5000 in your browser.")
    app.run(debug=True, host='0.0.0.0', port=5000)
