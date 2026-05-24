import os
from flask import Blueprint, request, jsonify
import requests
import json
from dotenv import load_dotenv
load_dotenv('F:/jinAI/.env')

ai_bp = Blueprint('ai', __name__)

# DeepSeek API配置
API_KEY = os.getenv('DEEPSEEK_API_KEY')
BASE_URL = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')

@ai_bp.route('/api/ai/chat', methods=['POST'])
def ai_chat():
    try:
        data = request.json
        user_input = data.get('message')
        
        if not user_input:
            return jsonify({'error': '请输入问题'}), 400
        
        # 构建请求体
        payload = {
            "model": "deepseek-chat",
            "messages": [
                {
                    "role": "system",
                    "content": "你是一个纪检监察知识专家，专注于提供纪检监察相关的专业知识和解答。请根据用户的问题，提供准确、专业的回答。回答要求：语句规范，段落分段清晰，逻辑结构清楚，避免使用特殊符号，不使用Markdown格式，直接输出纯文本内容。"
                },
                {
                    "role": "user",
                    "content": user_input
                }
            ],
            "temperature": 0.7,
            "max_tokens": 1024
        }
        
        # 发送请求到DeepSeek API
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_KEY}"
        }
        
        response = requests.post(f"{BASE_URL}/chat/completions", headers=headers, json=payload)
        response.raise_for_status()
        
        # 解析响应
        result = response.json()
        answer = result['choices'][0]['message']['content']
        
        return jsonify({'answer': answer})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
