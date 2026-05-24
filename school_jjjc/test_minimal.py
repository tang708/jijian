import os
import requests
import json
import time
from dotenv import load_dotenv
load_dotenv('F:/jinAI/.env')

# DeepSeek API配置
API_KEY = os.getenv('DEEPSEEK_API_KEY')
BASE_URL = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')

def test_single_url():
    """测试单个URL的处理"""
    url = "https://xian.qinfeng.gov.cn/info/1036/5758.htm"
    
    print(f"测试URL: {url}")
    
    # 获取网页内容（非常简化）
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        content = response.text[:500]  # 只取前500字符
        print(f"获取到内容长度: {len(content)} 字符")
    except Exception as e:
        print(f"获取内容失败: {e}")
        return
    
    # 构建极简提示词
    prompt = f"""
提取违纪人员信息：{content}
输出JSON: [{{"name":"姓名","type":"类型","time":"YYYY-MM","event":"事件","url":"{url}"}}]
"""
    
    print("调用DeepSeek API...")
    try:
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
                'max_tokens': 200,
                'timeout': 15
            },
            timeout=15
        )
        
        print(f"API响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("API调用成功！")
            print(f"响应: {result}")
        else:
            print(f"API调用失败: {response.text}")
            
    except Exception as e:
        print(f"API调用出错: {e}")

if __name__ == "__main__":
    test_single_url()