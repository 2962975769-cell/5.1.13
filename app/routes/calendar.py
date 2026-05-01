from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from datetime import datetime, date, timedelta
from app import db
from app.models import OutfitCalendar

calendar = Blueprint('calendar', __name__)

@calendar.route('/')
def index():
    today = date.today()
    year = request.args.get('year', today.year, type=int)
    month = request.args.get('month', today.month, type=int)
    
    first_day = date(year, month, 1)
    last_day = date(year, month + 1, 1) - timedelta(days=1)
    
    outfits = OutfitCalendar.query.filter(
        OutfitCalendar.date >= first_day,
        OutfitCalendar.date <= last_day
    ).all()
    
    outfit_dict = {}
    for outfit in outfits:
        outfit_dict[outfit.date.day] = outfit
    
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
        'outfits': outfit_dict,
        'prev_month': prev_month,
        'prev_year': prev_year,
        'next_month': next_month,
        'next_year': next_year
    }
    
    return render_template('calendar/index.html', calendar=calendar_data)

@calendar.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        outfit_date = datetime.strptime(request.form.get('date'), '%Y-%m-%d').date()
        description = request.form.get('description', '')
        clothes = request.form.getlist('clothes')
        
        outfit = OutfitCalendar(
            date=outfit_date,
            description=description,
            clothes_ids=','.join(clothes) if clothes else ''
        )
        
        db.session.add(outfit)
        db.session.commit()
        flash('穿搭记录添加成功！')
        return redirect(url_for('calendar.index', year=outfit_date.year, month=outfit_date.month))
    
    from app.models import Clothing
    clothes = Clothing.query.all()
    selected_date = request.args.get('date', date.today().strftime('%Y-%m-%d'))
    
    return render_template('calendar/add.html', clothes=clothes, selected_date=selected_date)

@calendar.route('/<int:id>')
def detail(id):
    outfit = OutfitCalendar.query.get_or_404(id)
    
    from app.models import Clothing
    selected_clothes = []
    if outfit.clothes_ids:
        clothes_ids = [int(cid) for cid in outfit.clothes_ids.split(',') if cid]
        selected_clothes = Clothing.query.filter(Clothing.id.in_(clothes_ids)).all()
    
    return render_template('calendar/detail.html', outfit=outfit, clothes=selected_clothes)

@calendar.route('/<int:id>/edit', methods=['GET', 'POST'])
def edit(id):
    outfit = OutfitCalendar.query.get_or_404(id)
    
    if request.method == 'POST':
        outfit.date = datetime.strptime(request.form.get('date'), '%Y-%m-%d').date()
        outfit.description = request.form.get('description', '')
        clothes = request.form.getlist('clothes')
        outfit.clothes_ids = ','.join(clothes) if clothes else ''
        
        db.session.commit()
        flash('穿搭记录更新成功！')
        return redirect(url_for('calendar.detail', id=outfit.id))
    
    from app.models import Clothing
    clothes = Clothing.query.all()
    selected_clothes = []
    if outfit.clothes_ids:
        selected_clothes = [int(cid) for cid in outfit.clothes_ids.split(',') if cid]
    
    return render_template('calendar/edit.html', outfit=outfit, clothes=clothes, selected_clothes=selected_clothes)

@calendar.route('/<int:id>/delete', methods=['POST'])
def delete(id):
    outfit = OutfitCalendar.query.get_or_404(id)
    year = outfit.date.year
    month = outfit.date.month
    
    db.session.delete(outfit)
    db.session.commit()
    flash('穿搭记录已删除！')
    return redirect(url_for('calendar.index', year=year, month=month))
