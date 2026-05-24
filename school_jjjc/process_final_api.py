import os
import json
import re
import requests
from bs4 import BeautifulSoup
import time

# 配置
OUT_FILE = 'out.txt'
RESULT_FILE = 'jieguo.txt'

from dotenv import load_dotenv
load_dotenv('F:/jinAI/.env')

# DeepSeek API配置
API_KEY = os.getenv('DEEPSEEK_API_KEY')
BASE_URL = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def get_page_content(url):
    """获取网页内容并提取纯文本"""
    try:
        print(f"获取内容: {url}")
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 提取正文
        content = soup.get_text(separator='\n', strip=True)
        
        # 清理文本
        content = re.sub(r'\s+', ' ', content)
        content = content[:500]  # 限制长度，避免超时
        print(f"内容长度: {len(content)} 字符")
        return content
    except Exception as e:
        print(f"获取内容失败: {e}")
        return None

def extract_info_with_deepseek(content, url):
    """使用DeepSeek API提取信息（修复JSON解析问题）"""
    if not content:
        return None
    
    # 构建提示词
    prompt = f"""
你是一名专业的纪检监察信息分析师，请从以下曝光台内容中提取结构化信息：

{content}

**提取要求**：
- 提取所有违纪人员信息，每人一条记录
- 姓名：仅中文姓名
- 类型：中央八大项或违纪
- 时间：格式YYYY-MM
- 事件：违纪行为和处理结果
- 所在链接：{url}

**输出格式**：
请以JSON数组格式输出，例如：
[
  {{
    "name": "张三",
    "type": "中央八大项",
    "time": "2023-05",
    "event": "违规收受礼品礼金，受到党内警告处分",
    "url": "{url}"
  }}
]

**重要提示**：
- 确保JSON格式正确，无语法错误
- URL字段不要添加反引号或其他格式
- 事件描述要完整，不要被截断
- 只输出JSON，不要添加其他内容
"""
    
    max_retries = 2
    for retry in range(max_retries):
        try:
            print(f"调用DeepSeek API (尝试 {retry + 1}/{max_retries})")
            time.sleep(0.5)
            
            # 发送API请求
            response = requests.post(
                f"{BASE_URL}/chat/completions",
                headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {API_KEY}'
                },
                json={
                    'model': 'deepseek-chat',
                    'messages': [
                        {'role': 'system', 'content': '你是纪检监察信息分析师，擅长提取违纪人员信息'},
                        {'role': 'user', 'content': prompt}
                    ],
                    'temperature': 0.1,
                    'max_tokens': 300,
                    'timeout': 10
                },
                timeout=10
            )
            
            print(f"API响应状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                
                if 'choices' in result and len(result['choices']) > 0:
                    content = result['choices'][0]['message']['content']
                    print("API调用成功！")
                    
                    # 处理可能的Markdown代码块
                    if content.strip().startswith('```json'):
                        content = content.strip().split('```json')[1].split('```')[0].strip()
                    
                    print("API返回内容:")
                    print(content)
                    
                    # 尝试解析JSON
                    try:
                        # 清理JSON中的问题
                        # 1. 移除URL中的反引号
                        content = re.sub(r'`([^`]+)`', r'\1', content)
                        # 2. 规范化空白
                        content = re.sub(r'\s+', ' ', content)
                        # 3. 确保字符串正确结束
                        content = content.rstrip().rstrip(',')
                        
                        # 4. 尝试找到JSON结束位置
                        if not content.endswith(']'):
                            # 尝试找到最后一个有效的对象
                            last_brace = content.rfind('}')
                            if last_brace != -1:
                                content = content[:last_brace+1] + ']'
                        
                        info = json.loads(content)
                        print(f"解析成功，获得 {len(info)} 条记录")
                    except json.JSONDecodeError as e:
                        print(f"解析JSON失败: {e}")
                        print("尝试修复JSON...")
                        
                        # 尝试修复JSON
                        try:
                            # 更强大的修复逻辑
                            # 1. 清理特殊字符
                            content = re.sub(r'[^\x00-\x7F]+', ' ', content)
                            # 2. 确保所有字符串都有引号
                            content = re.sub(r'([{,]\s*)([a-zA-Z0-9_]+)(\s*:)', r'\1"\2"\3', content)
                            # 3. 尝试找到有效的JSON部分
                            json_match = re.search(r'\[.*?\]', content, re.DOTALL)
                            if json_match:
                                content = json_match.group(0)
                            
                            info = json.loads(content)
                            print("修复后成功解析JSON")
                        except Exception as fix_error:
                            print(f"修复失败: {fix_error}")
                            if retry < max_retries - 1:
                                print("将重试...")
                                continue
                            return None
                    
                    # 确保返回的是数组
                    if isinstance(info, dict):
                        info = [info]
                    
                    # 验证并清理结果
                    cleaned_info = []
                    for item in info:
                        if isinstance(item, dict):
                            name = item.get('name', '').strip()
                            if re.fullmatch(r'[\u4e00-\u9fa5]{2,4}', name):
                                cleaned_item = {
                                    'name': name,
                                    'type': item.get('type', '违纪'),
                                    'time': item.get('time', '未知'),
                                    'event': item.get('event', '未知'),
                                    'url': url
                                }
                                cleaned_info.append(cleaned_item)
                    
                    if cleaned_info:
                        print(f"清理后获得 {len(cleaned_info)} 条有效记录")
                        return cleaned_info
                    else:
                        print("无有效记录")
                        return None
            else:
                print(f"API调用失败: {response.text}")
                if retry < max_retries - 1:
                    continue
                return None
                
        except Exception as e:
            print(f"API调用出错: {e}")
            if retry < max_retries - 1:
                print("将重试...")
                continue
            return None

def main():
    """主函数"""
    print("开始处理out.txt中的URL...")
    print("=" * 80)
    
    # 读取URL
    if not os.path.exists(OUT_FILE):
        print("未找到out.txt文件")
        return
    
    with open(OUT_FILE, 'r', encoding='utf-8') as f:
        urls = [line.strip() for line in f if line.strip()]
    
    print(f"共读取到 {len(urls)} 个URL")
    print("=" * 80)
    
    processed_urls = []
    results = []
    
    for i, url in enumerate(urls, 1):
        print(f"\n处理 {i}/{len(urls)}: {url}")
        
        # 获取内容
        content = get_page_content(url)
        if not content:
            continue
        
        # 只使用API提取
        info_list = extract_info_with_deepseek(content, url)
        if info_list:
            results.extend(info_list)
            processed_urls.append(url)
        
        # 延迟
        time.sleep(0.5)
    
    # 保存结果
    if results:
        with open(RESULT_FILE, 'a', encoding='utf-8') as f:
            f.write("\n" + "=" * 200 + "\n")
            f.write("特别声明：以下记录是通过网页内容提取并经DeepSeek API分析生成的\n")
            f.write("=" * 200 + "\n")
            
            for result in results:
                f.write(f"{result['name']}\t{result['type']}\t{result['time']}\t{result['event']}\t{result['url']}\n")
                f.write("-" * 200 + "\n")
        
        print(f"\n已将 {len(results)} 条结果追加到 {RESULT_FILE}")
    
    # 更新out.txt
    if processed_urls:
        remaining_urls = [url for url in urls if url not in processed_urls]
        with open(OUT_FILE, 'w', encoding='utf-8') as f:
            for url in remaining_urls:
                f.write(f"{url}\n")
        print(f"\n已更新 {OUT_FILE}，移除了 {len(processed_urls)} 个已处理的URL")
    
    print("\n" + "=" * 80)
    print("处理完成！")

if __name__ == "__main__":
    main()