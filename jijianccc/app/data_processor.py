import os
import re
from collections import defaultdict

def process_data():
    # 读取数据文件
    file_path = 'f:\\jijianccc\\jieguo.txt'
    data = []
    yearly_stats = defaultdict(int)
    type_stats = defaultdict(int)
    detailed_type_stats = defaultdict(lambda: defaultdict(int))
    
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 解析数据
    for line in lines:
        line = line.strip()
        if not line or line.startswith('=') or line.startswith('-'):
            continue
        
        # 分割数据
        parts = line.split('\t')
        if len(parts) >= 4:
            name = parts[0]
            violation_type = parts[1]
            time = parts[2]
            event = parts[3]
            link = parts[4] if len(parts) > 4 else ''
            
            # 提取年份
            year_match = re.search(r'\d{4}', time)
            if year_match:
                year = year_match.group()
                yearly_stats[year] += 1
            
            # 统计违纪类型
            type_stats[violation_type] += 1
            
            # 提取详细类型
            if '受贿' in event:
                detailed_type_stats[violation_type]['受贿'] += 1
            elif '贪污' in event:
                detailed_type_stats[violation_type]['贪污'] += 1
            elif '公车私用' in event:
                detailed_type_stats[violation_type]['公车私用'] += 1
            elif '赌博' in event:
                detailed_type_stats[violation_type]['赌博'] += 1
            elif '违规发放' in event:
                detailed_type_stats[violation_type]['违规发放'] += 1
            elif '大操大办' in event:
                detailed_type_stats[violation_type]['大操大办'] += 1
            elif '履职不到位' in event:
                detailed_type_stats[violation_type]['履职不到位'] += 1
            else:
                detailed_type_stats[violation_type]['其他'] += 1
            
            data.append({
                'name': name,
                'type': violation_type,
                'time': time,
                'event': event,
                'link': link
            })
    
    # 转换为有序字典
    sorted_yearly_stats = dict(sorted(yearly_stats.items()))
    sorted_type_stats = dict(sorted(type_stats.items(), key=lambda x: x[1], reverse=True))
    
    return {
        'data': data,
        'yearly_stats': sorted_yearly_stats,
        'type_stats': sorted_type_stats,
        'detailed_type_stats': detailed_type_stats
    }
