# 机建竞赛项目

校级机建竞赛综合项目，包含信息采集分析与智能问答两个子系统。

## 技术栈

- **jijianccc**: Flask + DeepSeek API（智能问答 Web 应用）
- **school_jjjc**: Django + BeautifulSoup + DeepSeek API（网页采集与 AI 分析）

## 功能

### jijianccc — 智能问答系统
- Flask Web 应用，提供 AI 对话接口
- 接入 DeepSeek API 进行智能问答
- 数据处理与分析功能

### school_jjjc — 信息采集分析
- 批量爬取指定网页数据
- DeepSeek API 智能提取结构化信息
- Django ORM 存储与查询
- CSV 数据导出

## 快速开始

### jijianccc
```bash
cd jijianccc
pip install -r requirements.txt
python run.py
```

### school_jjjc
```bash
cd school_jjjc
pip install -r requirements.txt
python manage.py runserver
```

## 环境变量

需要配置 `DEEPSEEK_API_KEY` 和 `DEEPSEEK_BASE_URL` 环境变量。
