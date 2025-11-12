# 豆瓣电影推荐系统

基于豆瓣电影数据和Gemini AI的智能电影推荐系统。

## 功能

1. **爬取电影数据** (`douban_scraper.py`)
   - 从豆瓣电影正在热映页面爬取前20部电影信息
   - 包括：片名、导演、主演、类型、上映日期、评分、剧情简介

2. **AI电影推荐** (`movie_recommender.py`)
   - 使用Google Gemini 2.0 Flash模型
   - 根据用户喜好智能推荐最合适的电影

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 1. 爬取电影数据

```bash
python douban_scraper.py
```

执行后会生成：
- `movies_data.json` - 电影数据文件
- `douban_movies.html` - 页面源码

### 2. 设置Gemini API密钥

首先需要获取Google AI Studio的API密钥：https://aistudio.google.com/apikey

然后设置环境变量：

**PowerShell:**
```powershell
$env:GEMINI_API_KEY='your_api_key_here'
```

**Windows CMD:**
```cmd
set GEMINI_API_KEY=your_api_key_here
```

**Linux/Mac:**
```bash
export GEMINI_API_KEY='your_api_key_here'
```

### 3. 获取电影推荐

#### 方式A：网页版（推荐）

1. 启动Web服务器：
```bash
python app.py
```

2. 在浏览器中打开：http://localhost:5000

3. 在网页输入框中输入您的电影喜好，点击"获取推荐"

网页会显示：
- AI推荐理由
- 推荐电影的完整信息（片名、导演、主演、类型、上映日期、评分、剧情简介）

#### 方式B：命令行版

**命令行参数：**
```bash
python movie_recommender.py 我喜欢科幻片
```

**交互式输入：**
```bash
python movie_recommender.py
```
然后按提示输入您的喜好。

## 示例

```bash
# 示例1：喜欢动作片
python movie_recommender.py 我喜欢动作片，特别是有精彩打斗场面的

# 示例2：喜欢悬疑片
python movie_recommender.py 我想看悬疑惊悚片

# 示例3：喜欢高分电影
python movie_recommender.py 我想看评分高的剧情片
```

## 文件说明

- `douban_scraper.py` - 豆瓣电影爬虫脚本
- `movie_recommender.py` - AI电影推荐脚本（命令行版）
- `app.py` - Web应用服务器（网页版推荐系统）
- `templates/index.html` - 网页前端界面
- `movies_data.json` - 爬取的电影数据（UTF-8编码）
- `douban_movies.html` - 豆瓣页面源码
- `requirements.txt` - Python依赖包列表

## 依赖包

- `requests` - HTTP请求库
- `beautifulsoup4` - HTML解析库
- `google-generativeai` - Google Gemini AI SDK
- `flask` - Web框架

## 注意事项

1. 爬虫会在每次请求详情页时延迟1秒，避免被反爬虫机制封禁
2. 需要有效的Gemini API密钥才能使用推荐功能
3. 所有数据文件使用UTF-8编码
