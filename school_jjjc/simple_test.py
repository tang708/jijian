import urllib.request
from html.parser import HTMLParser
import re

# 配置
OUTPUT_FILE = 'f:\\school_jjjc\\jieguo.txt'
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

class SimpleHTMLParser(HTMLParser):
    """简单的HTML解析器，用于提取标题和内容"""
    def __init__(self):
        super().__init__()
        self.title = ""
        self.content = []
        self.in_title = False
        self.in_content = False
    
    def handle_starttag(self, tag, attrs):
        if tag == 'title':
            self.in_title = True
        elif tag in ['div', 'article']:
            # 检查是否为内容区域
            for attr_name, attr_value in attrs:
                if attr_name == 'class' and any(keyword in attr_value for keyword in ['content', 'article', 'main']):
                    self.in_content = True
                elif attr_name == 'id' and attr_value in ['content', 'article', 'main']:
                    self.in_content = True
    
    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False
        elif tag in ['div', 'article']:
            self.in_content = False
    
    def handle_data(self, data):
        if self.in_title:
            self.title += data
        elif self.in_content:
            self.content.append(data)

def parse_page(url):
    """解析网页内容，提取关键信息"""
    try:
        # 创建请求对象
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15) as response:
            html_content = response.read().decode('utf-8', errors='ignore')
        
        # 使用自定义解析器
        parser = SimpleHTMLParser()
        parser.feed(html_content)
        
        title = parser.title.strip()
        content = ' '.join(parser.content).strip()
        
        # 提取发布时间
        time_str = ""
        time_patterns = [
            r'\d{4}-\d{2}-\d{2}',  # YYYY-MM-DD
            r'\d{2}-\d{2}-\d{4}',  # DD-MM-YYYY
            r'\d{4}年\d{1,2}月\d{1,2}日'  # YYYY年MM月DD日
        ]
        
        for pattern in time_patterns:
            matches = re.findall(pattern, html_content)
            if matches:
                time_str = matches[0]
                break
        
        # 简单分类
        category = classify_content(title + " " + content)
        
        return {
            'url': url,
            'title': title,
            'time': time_str,
            'content': content[:500],  # 限制内容长度
            'category': category
        }
        
    except Exception as e:
        print(f"解析URL {url} 出错: {e}")
        return {
            'url': url,
            'title': "",
            'time': "",
            'content': "",
            'category': "未知"
        }

def classify_content(text):
    """简单分类内容"""
    # 关键词分类
    categories = {
        '反贪': ['受贿', '贪污', '腐败', '滥用职权', '职务犯罪', '贿赂'],
        '违纪': ['违纪', '违规', '违反', '处分', '警告', '记过'],
        '中央八大项': ['八项规定', '四风', '官僚主义', '形式主义'],
        '改进调查研究': ['调查研究', '调研', '走访'],
        '精简会议活动': ['会议', '精简会议', '文山会海'],
        '精简文件简报': ['文件', '简报', '精简文件'],
        '规范出访活动': ['出访', '考察', '外事'],
        '改进警卫工作': ['警卫', '安保'],
        '改进新闻报道': ['新闻报道', '宣传'],
        '严格文稿发表': ['文稿', '发表', '文章'],
        '厉行勤俭节约': ['勤俭节约', '浪费', '公款消费', '大吃大喝']
    }
    
    for category, keywords in categories.items():
        for keyword in keywords:
            if keyword in text:
                return category
    
    return '其他'

def main():
    """主函数"""
    print("开始处理...")
    
    # 测试URL
    test_urls = [
        "https://xian.qinfeng.gov.cn/info/1036/33613.htm",
        "https://xian.qinfeng.gov.cn/info/1036/42152.htm",
        "https://xian.qinfeng.gov.cn/info/1036/41982.htm"
    ]
    
    # 解析每个URL
    results = []
    total = len(test_urls)
    for i, url in enumerate(test_urls, 1):
        print(f"处理 {i}/{total}: {url}")
        result = parse_page(url)
        results.append(result)
    
    # 保存结果到文件
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write("曝光台内容分析结果\n")
        f.write("=" * 80 + "\n\n")
        
        for i, result in enumerate(results, 1):
            f.write(f"第 {i} 条\n")
            f.write(f"URL: {result['url']}\n")
            f.write(f"标题: {result['title']}\n")
            f.write(f"时间: {result['time']}\n")
            f.write(f"分类: {result['category']}\n")
            f.write(f"内容: {result['content']}\n")
            f.write("-" * 80 + "\n\n")
    
    print(f"处理完成！结果已保存到 {OUTPUT_FILE}")
    print(f"共处理 {len(results)} 个URL")

if __name__ == "__main__":
    main()