import os
import requests
import json
from dotenv import load_dotenv
load_dotenv('F:/jinAI/.env')

# DeepSeek API配置
API_KEY = os.getenv('DEEPSEEK_API_KEY')
BASE_URL = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')
OUTPUT_FILE = 'f:\\school_jjjc\\test_result.txt'

# 测试内容（基于提供的网页内容）
test_content = """
未央区城市管理综合行政执法大队未央宫中队原队长王涛违规收受消费卡和礼金问题。2018年6月，王涛利用职务便利为他人谋取利益，违规收受5000元微信红包；2019年10月，收受管理服务对象1张某温泉度假酒店储值卡，价值1000元。2022年4月，王涛受到党内严重警告、降级处分，免去其未央宫中队中队长职务，违纪所得予以收缴。

阎良区住房和城乡建设局住房保障中心原负责人盛广德违规借用管理服务对象车辆旅游问题。2015年8月至9月，盛广德利用职务便利，违规借用管理服务对象车辆前往西藏旅游，后将车辆归还，未支付任何费用。2021年10月，盛广德受到党内警告处分。
"""

test_url = "https://xian.qinfeng.gov.cn/info/1036/27835.htm"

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

**提取字段要求**：
1. **姓名**：违纪人员的完整中文姓名（2-4个汉字），仅提取姓名，不包含职务、单位等信息
2. **类型**：违纪类型，从以下选项中选择：
   - 中央八大项（涉及八项规定、四风问题，如违规收受礼品礼金、违规接受宴请、违规使用公车等）
   - 违纪（其他违纪违法行为，如受贿、贪污、挪用公款等）
3. **时间**：违纪行为发生或处理的时间，**统一格式为YYYY-MM**
4. **事件**：该人员的违纪行为详细描述，包含：
   - 违规具体行为
   - 处理结果（如受到的处分）
5. **所在链接**：原始网页链接（保持不变）

**处理规则**：
- 仅提取与违纪相关的信息，忽略无关内容
- 姓名提取要准确，避免提取职务或单位名称
- 时间格式必须统一为YYYY-MM，优先使用处理时间
- 事件描述要完整、准确，包含关键信息
- 如果同一篇文章提到多人，**为每人生成一条独立记录**
- 如果信息不完整，尽量根据上下文推断，无法推断的字段填“未知”

**输入内容**：
{content}

**输出格式**：
请以JSON数组格式输出，每个元素为一个人员信息对象，字段名严格按照以下格式：
[
  {{
    "name": "姓名1",
    "type": "类型1",
    "time": "时间1",
    "event": "事件描述1",
    "url": "{url}"
  }},
  {{
    "name": "姓名2",
    "type": "类型2",
    "time": "时间2",
    "event": "事件描述2",
    "url": "{url}"
  }}
]
"""
    
    # 调用DeepSeek API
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
                    {'role': 'system', 'content': '你是一名专业的纪检监察信息分析师，擅长从文本中提取结构化信息，能够准确识别多人违纪情况并为每人生成独立记录。'},
                    {'role': 'user', 'content': prompt}
                ],
                'temperature': 0.1,
                'max_tokens': 1000,
                'timeout': 30
            },
            timeout=30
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
            except json.JSONDecodeError as e:
                print(f"解析JSON失败: {e}")
                print(f"原始响应: {content[:500]}...")
                return None
            
            # 确保返回的是数组
            if isinstance(info, dict):
                info = [info]
            
            return info
        return None
    except Exception as e:
        print(f"调用DeepSeek API出错: {e}")
        return None

def main():
    """主函数"""
    print("开始测试DeepSeek API...")
    
    # 使用DeepSeek API提取信息
    info_list = extract_info_with_deepseek(test_content, test_url)
    
    if info_list:
        print(f"成功提取 {len(info_list)} 条人员信息")
        
        # 保存结果到文件
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            f.write("姓名\t类型\t时间\t事件\t所在链接\n")
            f.write("=" * 150 + "\n")
            
            for item in info_list:
                name = item.get('name', '未知')
                type_ = item.get('type', '违纪')
                time = item.get('time', '未知')
                event = item.get('event', '未知')
                url = item.get('url', '未知')
                f.write(f"{name}\t{type_}\t{time}\t{event}\t{url}\n")
            
            f.write("=" * 150 + "\n")
            
            # 分析总结
            category_count = {}
            for item in info_list:
                category = item.get('type', '违纪')
                category_count[category] = category_count.get(category, 0) + 1
            
            f.write("\n分析总结：\n")
            f.write(f"1. 共分析了 {len(info_list)} 个曝光台案例\n")
            f.write("2. 分类结果：\n")
            for cat, cnt in category_count.items():
                f.write(f"   - {cat}：{cnt}件\n")
            f.write("3. 主要问题类型：\n")
            f.write("   - 违规收受礼品礼金\n")
            f.write("   - 违规使用公车\n")
            f.write("   - 其他严重违纪违法问题\n")
            f.write("\n" + "=" * 150 + "\n")
        
        print(f"测试完成！结果已保存到 {OUTPUT_FILE}")
    else:
        print("提取失败，请检查API配置和网络连接")

if __name__ == "__main__":
    main()