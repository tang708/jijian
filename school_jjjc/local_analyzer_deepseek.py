import os
import csv
import re
import requests
from bs4 import BeautifulSoup
import json
import time

# 配置
DATA_DIR = 'f:\\school_jjjc\\Data'
OUTPUT_FILE = 'f:\\school_jjjc\\jieguo.txt'

from dotenv import load_dotenv
load_dotenv('F:/jinAI/.env')

# DeepSeek API配置
API_KEY = os.getenv('DEEPSEEK_API_KEY')
BASE_URL = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def get_sample_urls():
    """读取CSV文件，提取所有URL"""
    urls = []
    # 读取所有CSV文件
    files = sorted([f for f in os.listdir(DATA_DIR) if f.endswith('.csv')])
    
    for filename in files:
        filepath = os.path.join(DATA_DIR, filename)
        try:
            with open(filepath, 'r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if 'url' in row and row['url']:
                        url = row['url']
                        if url not in urls:  # 避免重复添加
                            urls.append(url)
        except Exception as e:
            print(f"读取文件 {filename} 出错: {e}")
    
    print(f"共提取到 {len(urls)} 个URL")
    return urls

def get_page_content(url):
    """获取网页内容并提取正文"""
    try:
        print(f"正在获取URL内容: {url}")
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 提取正文（根据实际网页结构调整）
        content_div = soup.find('div', class_='content') or soup.find('div', id='content')
        if not content_div:
            # 如果找不到内容区域，提取所有文本
            content = soup.get_text(separator='\n', strip=True)
        else:
            content = content_div.get_text(separator='\n', strip=True)
        
        # 清理文本
        content = re.sub(r'\s+', ' ', content)  # 合并空白字符
        content = content[:4000]  # 限制长度，避免超出API上下文窗口
        print(f"成功获取URL内容，长度: {len(content)} 字符")
        return content
    except requests.exceptions.Timeout:
        print(f"获取URL {url} 超时")
        return None
    except requests.exceptions.HTTPError as e:
        print(f"获取URL {url} HTTP错误: {e}")
        return None
    except Exception as e:
        print(f"获取URL {url} 内容出错: {e}")
        return None

def normalize_time(time_str):
    """规范化时间格式为YYYY-MM"""
    if not time_str or time_str == '未知':
        return '未知'
    
    # 移除空白字符
    time_str = time_str.strip()
    
    # 处理已经是YYYY-MM格式的情况
    if re.fullmatch(r'\d{4}-\d{2}', time_str):
        return time_str
    
    # 处理YYYY年MM月格式
    match = re.search(r'(\d{4})年(\d{1,2})月', time_str)
    if match:
        year = match.group(1)
        month = match.group(2).zfill(2)
        return f"{year}-{month}"
    
    # 处理YYYY年格式（默认12月）
    match = re.search(r'(\d{4})年', time_str)
    if match:
        year = match.group(1)
        return f"{year}-12"
    
    # 处理只有年份的情况
    match = re.search(r'\d{4}', time_str)
    if match:
        year = match.group(1)
        return f"{year}-12"
    
    return '未知'

def extract_info_with_deepseek(content, url):
    """使用DeepSeek API提取信息"""
    if not content:
        return None
    
    # 构建提示词
    prompt = f"""
你是一名专业的纪检监察信息分析师，请从以下曝光台网页内容中提取结构化信息：

**核心任务**：
- 提取文章中提到的所有违纪人员信息，**每人一条记录**，严格区分不同人员
- 确保信息准确无误，不遗漏、不重复
- 对于同一篇文章中提到的多人，必须为每个人生成独立的记录

**提取字段要求**：
1. **姓名**：违纪人员的完整中文姓名（2-4个汉字），仅提取姓名，不包含职务、单位等信息
   - 示例：正确提取"张三"，错误提取"张三主任"
2. **类型**：违纪类型，从以下选项中选择：
   - 中央八大项（涉及八项规定、四风问题，如违规收受礼品礼金、违规接受宴请、违规使用公车、违规发放津补贴、违规公款旅游等）
   - 违纪（其他违纪违法行为，如受贿、贪污、挪用公款、滥用职权等）
3. **时间**：违纪行为发生或处理的时间，**统一格式为YYYY-MM**
   - 示例：2023-05（正确），2023年5月（错误，需要转换）
4. **事件**：该人员的违纪行为详细描述，包含：
   - 违规具体行为
   - 处理结果（如受到的处分）
5. **所在链接**：原始网页链接，固定为：{url}（直接使用此值，不要修改或添加其他内容）

**处理规则**：
- 仅提取与违纪相关的信息，忽略无关内容
- 姓名提取要准确，避免提取职务或单位名称
- 时间格式必须统一为YYYY-MM，优先使用处理时间
- 事件描述要完整、准确，包含关键信息
- 如果同一篇文章提到多人，**为每人生成一条独立记录**
- 如果信息不完整，尽量根据上下文推断，无法推断的字段填"未知"
- 对于团伙违纪案例，必须为每个涉案人员生成独立记录

**输入内容**：
{content}

**输出格式**：
请以JSON数组格式输出，每个元素为一个人员信息对象，字段名严格按照以下格式：
[
  {{
    "name": "张三",
    "type": "中央八大项",
    "time": "2023-05",
    "event": "违规收受礼品礼金，受到党内警告处分",
    "url": "{url}"
  }},
  {{
    "name": "李四",
    "type": "违纪",
    "time": "2023-06",
    "event": "受贿10万元，受到开除党籍、开除公职处分",
    "url": "{url}"
  }}
]

**重要提示**：
- 请确保输出是有效的JSON格式，可直接被Python的json.loads()解析
- 每个人员必须是独立的JSON对象，严格每人一条记录
- 不要在输出中包含任何额外的说明文字或注释
- 确保"url"字段的值与提供的原始URL完全一致，不要修改或添加其他内容
"""
    
    # 调用DeepSeek API
    max_retries = 3
    for retry in range(max_retries):
        try:
            print(f"正在调用DeepSeek API (尝试 {retry + 1}/{max_retries})")
            # 添加请求间隔，避免频率过高
            time.sleep(1)
            
            # 配置更可靠的会话
            session = requests.Session()
            adapter = requests.adapters.HTTPAdapter(max_retries=3)
            session.mount('https://', adapter)
            
            response = session.post(
                f"{BASE_URL}/chat/completions",
                headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {API_KEY}'
                },
                json={
                    'model': 'deepseek-chat',
                    'messages': [
                        {'role': 'system', 'content': '你是一名专业的纪检监察信息分析师，擅长从文本中提取结构化信息，能够准确识别多人违纪情况并为每人生成独立记录。'},
                        {'role': 'user', 'content': prompt}
                    ],
                    'temperature': 0.1,
                    'max_tokens': 1000,
                    'timeout': 60
                },
                timeout=60
            )
            response.raise_for_status()
            result = response.json()
            
            # 解析结果
            if 'choices' in result and len(result['choices']) > 0:
                content = result['choices'][0]['message']['content']
                # 处理可能的Markdown代码块
                if content.strip().startswith('```json'):
                    content = content.strip().split('```json')[1].split('```')[0].strip()
                
                # 尝试解析JSON
                try:
                    info = json.loads(content)
                    print(f"成功解析API响应，获得 {len(info)} 条记录" if isinstance(info, list) else "成功解析API响应")
                except json.JSONDecodeError as e:
                    print(f"解析JSON失败: {e}")
                    print(f"原始响应: {content[:500]}...")
                    
                    # 尝试修复JSON
                    try:
                        # 替换所有可能的乱码URL
                        fixed_content = re.sub(r'"url":\s*"[^"]*"', f'"url": "{url}"', content)
                        # 尝试再次解析
                        info = json.loads(fixed_content)
                        print("修复后成功解析JSON")
                    except:
                        if retry < max_retries - 1:
                            print("将重试API调用...")
                            continue
                        return None
                
                # 确保返回的是数组
                if isinstance(info, dict):
                    info = [info]
                
                # 验证并清理结果
                cleaned_info = []
                for item in info:
                    # 确保所有必要字段存在
                    if isinstance(item, dict):
                        # 清理姓名，确保只包含中文姓名
                        name = item.get('name', '').strip()
                        # 过滤掉包含职务的姓名
                        position_keywords = ['书记', '主任', '局长', '处长', '队长', '委员', '部长', '厅长', '科长', '股长', '院长', '校长', '经理', '主任', '书记', '主席', '副主席', '秘书长', '副秘书长', '委员', '副主任', '副县长', '副市长', '副省长', '副部长', '副厅长', '副局长', '副处长', '副科长', '副股长', '副院长', '副校长', '副经理', '副书记', '副主任委员']
                        if any(word in name for word in position_keywords):
                            # 尝试提取纯姓名
                            name_match = re.search(r'[\u4e00-\u9fa5]{2,4}', name)
                            if name_match:
                                name = name_match.group(0)
                            else:
                                continue
                        
                        # 使用更精确的正则表达式验证姓名
                        name_match = re.fullmatch(r'[\u4e00-\u9fa5]{2,4}', name)
                        if name_match:
                            cleaned_item = {
                                'name': name,
                                'type': item.get('type', '违纪'),
                                'time': normalize_time(item.get('time', '未知')),
                                'event': item.get('event', '未知'),
                                'url': url
                            }
                            cleaned_info.append(cleaned_item)
                        else:
                            # 尝试从事件描述中提取姓名
                            event = item.get('event', '')
                            event_name_match = re.search(r'[\u4e00-\u9fa5]{2,4}[^a-zA-Z0-9\u4e00-\u9fa5]', event)
                            if event_name_match:
                                potential_name = event_name_match.group(0).strip('、，。；：""\'\'（）()【】[]')
                                if re.fullmatch(r'[\u4e00-\u9fa5]{2,4}', potential_name):
                                    cleaned_item = {
                                        'name': potential_name,
                                        'type': item.get('type', '违纪'),
                                        'time': normalize_time(item.get('time', '未知')),
                                        'event': event,
                                        'url': url
                                    }
                                    cleaned_info.append(cleaned_item)
                
                if cleaned_info:
                    print(f"清理后获得 {len(cleaned_info)} 条有效记录")
                    return cleaned_info
                else:
                    print("清理后未获得有效记录")
                    return None
            return None
        except requests.exceptions.Timeout:
            print(f"API调用超时 (尝试 {retry + 1}/{max_retries})")
            if retry < max_retries - 1:
                print("将重试API调用...")
                continue
            return None
        except requests.exceptions.HTTPError as e:
            print(f"API调用HTTP错误: {e}")
            if retry < max_retries - 1:
                print("将重试API调用...")
                continue
            return None
        except Exception as e:
            print(f"调用DeepSeek API出错: {e}")
            if retry < max_retries - 1:
                print("将重试API调用...")
                continue
            return None

def main():
    """主函数"""
    print("开始处理...")
    
    # 获取所有URL
    urls = get_sample_urls()
    print(f"共提取到 {len(urls)} 个URL")
    
    # 检查是否有保存的进度
    progress_file = 'progress.json'
    processed_urls = set()
    
    if os.path.exists(progress_file):
        try:
            with open(progress_file, 'r', encoding='utf-8') as f:
                progress = json.load(f)
                processed_urls = set(progress.get('processed_urls', []))
                print(f"已处理 {len(processed_urls)} 个URL，将继续处理剩余URL")
        except Exception as e:
            print(f"读取进度文件出错: {e}")
    
    results = []
    failed_urls = []
    
    for i, url in enumerate(urls, 1):
        # 跳过已处理的URL
        if url in processed_urls:
            print(f"跳过已处理的URL ({i}/{len(urls)}): {url}")
            continue
        
        print(f"处理 {i}/{len(urls)}: {url}")
        
        # 获取网页内容
        content = get_page_content(url)
        if not content:
            # 标记为已处理（即使失败）
            processed_urls.add(url)
            failed_urls.append(url)
            continue
        
        # 使用DeepSeek API提取信息
        info_list = extract_info_with_deepseek(content, url)
        if info_list:
            # 添加所有人员信息到结果列表
            for info in info_list:
                results.append(info)
                print(f"成功提取: {info.get('name', '未知')} - {info.get('type', '未知')}")
        else:
            # 提取失败，记录URL
            failed_urls.append(url)
        
        # 标记为已处理
        processed_urls.add(url)
        
        # 每处理10个URL保存一次进度
        if i % 10 == 0:
            with open(progress_file, 'w', encoding='utf-8') as f:
                json.dump({'processed_urls': list(processed_urls)}, f, ensure_ascii=False)
            print(f"已保存进度，处理了 {i} 个URL")
    
    # 保存失败的URL到out.txt文件
    if failed_urls:
        with open('out.txt', 'w', encoding='utf-8') as f:
            f.write("获取失败的URL列表：\n")
            for url in failed_urls:
                f.write(f"{url}\n")
        print(f"已将 {len(failed_urls)} 个获取失败的URL保存到 out.txt 文件")
    
    # 去重（避免同一人多条记录）
    unique_results = []
    seen_persons = []
    
    for item in results:
        name = item.get('name', '')
        time = item.get('time', '')
        event = item.get('event', '')
        url = item.get('url', '')
        
        # 跳过姓名为未知的记录
        if name == '未知':
            continue
        
        # 检查是否为同一人
        is_duplicate = False
        for seen_item in seen_persons:
            seen_name = seen_item.get('name', '')
            seen_url = seen_item.get('url', '')
            
            # 如果姓名相同且来源链接相同，视为同一人
            if seen_name == name and seen_url == url:
                is_duplicate = True
                break
        
        if not is_duplicate:
            seen_persons.append(item)
            unique_results.append(item)
    
    # 生成结果文件
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write("姓名\t类型\t时间\t事件\t所在链接\n")
        f.write("=" * 200 + "\n")
        
        for item in unique_results:
            name = item.get('name', '未知')
            type_ = item.get('type', '违纪')
            time = item.get('time', '未知')
            event = item.get('event', '未知')
            url = item.get('url', '未知')
            f.write(f"{name}\t{type_}\t{time}\t{event}\t{url}\n")
            f.write("-" * 200 + "\n")
        
        f.write("=" * 200 + "\n")
        
        # 分析总结
        category_count = {}
        for item in unique_results:
            category = item.get('type', '违纪')
            category_count[category] = category_count.get(category, 0) + 1
        
        f.write("\n分析总结：\n")
        f.write("=" * 200 + "\n")
        f.write(f"1. 共分析了 {len(unique_results)} 个曝光台案例\n")
        f.write("2. 分类结果：\n")
        for cat, cnt in category_count.items():
            f.write(f"   - {cat}：{cnt}件\n")
        f.write("3. 主要问题类型：\n")
        f.write("   - 违规收受礼品礼金\n")
        f.write("   - 违规接受宴请\n")
        f.write("   - 违规使用公车\n")
        f.write("   - 违规发放津补贴\n")
        f.write("   - 套取挪用集体资金\n")
        f.write("   - 其他严重违纪违法问题\n")
        f.write("=" * 200 + "\n")
    
    print(f"处理完成！结果已保存到 {OUTPUT_FILE}")
    print(f"成功提取了 {len(unique_results)} 条人员信息，严格每人一条")

if __name__ == "__main__":
    main()