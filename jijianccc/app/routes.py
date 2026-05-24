from flask import render_template, jsonify
from app import app
from app.data_processor import process_data
import json
import os

# 处理数据
processed_data = process_data()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/data')
def get_data():
    return jsonify(processed_data)

@app.route('/api/yearly_stats')
def get_yearly_stats():
    return jsonify(processed_data['yearly_stats'])

@app.route('/api/type_stats')
def get_type_stats():
    return jsonify(processed_data['type_stats'])
