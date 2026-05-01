from flask import Blueprint, render_template, redirect, url_for, jsonify
from app.utils.weather import get_weather
from config import Config

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/weather')
def weather():
    city = Config.DEFAULT_CITY
    weather_data = get_weather(city)
    return jsonify(weather_data)
