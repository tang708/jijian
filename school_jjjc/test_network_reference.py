import os
import json
import requests
import time

from dotenv import load_dotenv
load_dotenv('F:/jinAI/.env')

# DeepSeek API配置
API_KEY = os.getenv('DEEPSEEK_API_KEY')
BASE_URL = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')

def test_specific_url():
    """测试特定URL的处理"""
    # 使用网络参考中的实际URL
    url = "https://xian.qinfeng.gov.cn/info/1036/5758.htm"
    
    print(f"测试URL: {url}")
    print("=" * 80)
    
    # 使用网络参考中的实际内容（确保有真实数据）
    content = """
蓝田县纪委通报14起违反中央八项规定精神问题：
1、蓝田县供销联社工业品公司经理兼党支部书记康海余，于2013年12月至2017年3月期间给包括本人在内的单位副经理刘小年等3人违规发放津补贴共计3.96万元，康海余违规领取1.34万元。康海余受到留党察看二年处分。
2、蓝田县交通局白鹿公共交通运输有限公司原总经理惠旺孙，在2015年至2016年期间，多次违规用公款为职工发实物及补贴，共计9.85万元。惠旺孙受到党内严重警告处分。
3、蓝田县国土局用地科干部兀永坤，负责管理鹿原片区宅基地用地审批，2013年2月，孟村镇李华村用村集体资金购买购物卡，春节前该村村委会主任刘石民将3张300元购物卡送给兀永坤，后兀永坤将该三张购物卡予以消费。兀永坤受到行政记过处分。
4、2013年2月26日，蓝田国土局原鹿塬土管所副所长梁德养在孟村镇李华村查看庄基时，接受李华村干部宴请，在灞桥区狄寨某饭店消费562元，由李华村集体账务支出。梁德养受到党内警告处分。
5、2006年至2013年期间，蓝田县孟村镇李华村非法买卖庄基地52户，收取资金51.4万元；2013年至2015年该村违规支出及报销不合理费用共计71558元，其中支出烟酒礼品52869元，招待费15529元，报销村委会成员话费及其他不合理费用3160元。李华村党支部书记刘稳基受到撤销党内职务处分，村委会主任刘石民、村会计刘开运受到党内严重警告处分。
"""
    
    print(f"使用网络参考内容，长度: {len(content)} 字符")
    print("=" * 80)
    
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
    "name": "康海余",
    "type": "中央八大项",
    "time": "2017-03",
    "event": "违规发放津补贴，受到留党察看二年处分",
    "url": "https://xian.qinfeng.gov.cn/info/1036/5758.htm"
  }}
]
"""
    
    try:
        print("调用DeepSeek API...")
        time.sleep(1)
        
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
                'max_tokens': 500,
                'timeout': 20
            },
            timeout=20
        )
        
        print(f"\nAPI响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("API调用成功！")
            
            # 处理响应
            if 'choices' in result and len(result['choices']) > 0:
                content = result['choices'][0]['message']['content']
                print(f"\nAPI返回内容:\n{content}")
                
                # 尝试解析JSON
                try:
                    # 处理代码块
                    if content.strip().startswith('```json'):
                        content = content.strip().split('```json')[1].split('```')[0].strip()
                    
                    info = json.loads(content)
                    print(f"\n成功解析JSON，获得 {len(info)} 条记录")
                    
                    # 显示结果
                    print("\n提取结果:")
                    print("-" * 80)
                    for item in info:
                        print(f"姓名: {item.get('name', '未知')}")
                        print(f"类型: {item.get('type', '未知')}")
                        print(f"时间: {item.get('time', '未知')}")
                        print(f"事件: {item.get('event', '未知')}")
                        print(f"链接: {item.get('url', '未知')}")
                        print("-" * 80)
                        
                    # 保存到文件
                    with open('test_result.txt', 'w', encoding='utf-8') as f:
                        f.write("姓名\t类型\t时间\t事件\t所在链接\n")
                        f.write("=" * 200 + "\n")
                        for item in info:
                            f.write(f"{item.get('name', '未知')}\t{item.get('type', '未知')}\t{item.get('time', '未知')}\t{item.get('event', '未知')}\t{item.get('url', '未知')}\n")
                            f.write("-" * 200 + "\n")
                    
                    print("\n结果已保存到 test_result.txt")
                    
                except json.JSONDecodeError as e:
                    print(f"\n解析JSON失败: {e}")
                    print(f"原始内容: {content}")
                    
        else:
            print(f"\nAPI调用失败: {response.text}")
            
    except Exception as e:
        print(f"\nAPI调用出错: {e}")

def main():
    """主函数"""
    print("开始测试DeepSeek API处理能力...")
    print("=" * 80)
    
    # 测试网络连接
    try:
        response = requests.get("https://www.baidu.com", timeout=3)
        print(f"网络连接测试: 成功 (状态码: {response.status_code})")
    except Exception as e:
        print(f"网络连接测试: 失败 - {e}")
        return
    
    print("=" * 80)
    
    # 测试API连接
    test_specific_url()

if __name__ == "__main__":
    main()