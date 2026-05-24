import os
import requests
import json
from dotenv import load_dotenv
load_dotenv('F:/jinAI/.env')

# DeepSeek API配置
API_KEY = os.getenv('DEEPSEEK_API_KEY')
BASE_URL = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')

def test_api():
    """测试DeepSeek API连接"""
    print("测试DeepSeek API连接...")
    
    try:
        # 简单的测试提示
        prompt = "你好，这是一个测试。请返回一个简单的JSON格式响应：{\"test\": \"success\"}"
        
        response = requests.post(
            f"{BASE_URL}/chat/completions",
            headers={
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {API_KEY}'
            },
            json={
                'model': 'deepseek-chat',
                'messages': [
                    {'role': 'user', 'content': prompt}
                ],
                'temperature': 0.1,
                'max_tokens': 100,
                'timeout': 10
            },
            timeout=10
        )
        
        print(f"API响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("API调用成功！")
            print("响应内容:")
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(f"API调用失败: {response.text}")
            
    except Exception as e:
        print(f"测试失败: {e}")

if __name__ == "__main__":
    test_api()