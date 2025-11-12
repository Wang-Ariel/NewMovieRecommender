# 豆瓣电影推荐系统

基于豆瓣电影数据和Gemini AI的智能电影推荐Web应用。

## 功能特性

- 🎬 **自动爬取豆瓣热映电影**：前20部电影的完整信息（片名、导演、主演、类型、上映日期、评分、剧情简介、海报）
- 🤖 **AI智能推荐**：基于Google Gemini 2.0 Flash模型，根据用户喜好推荐最合适的电影
- 🖼️ **电影海报轮播**：精美的电影海报展示，点击可跳转豆瓣详情页
- 🔄 **数据自动更新**：检测数据新鲜度，过期自动重新爬取
- 📱 **响应式设计**：支持桌面和移动设备
- 💜 **精美UI**：紫色渐变设计，流畅动画效果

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

### 3. 启动Web应用

```bash
python app.py
```

应用会自动：
- 检查电影数据是否为今日最新
- 如果数据过期，自动运行爬虫更新
- 启动Web服务器在 http://localhost:5000

### 4. 使用推荐功能

1. 在浏览器中打开：http://localhost:5000
2. 浏览首页的电影海报轮播，点击可跳转豆瓣详情页
3. 在输入框中描述您的电影喜好，例如：
   - "我喜欢科幻片，特别是有特效和动作场面的"
   - "我想看悬疑惊悚片"
   - "我喜欢高分剧情片"
4. 点击"获取推荐"按钮
5. AI会分析您的喜好并推荐最合适的电影，显示：
   - AI推荐理由
   - 电影海报
   - 完整的电影信息（导演、主演、类型、上映日期、评分、剧情简介）

## 项目结构

```
NewMovieRecommender/
├── app.py                  # Flask Web应用主程序
├── douban_scraper.py       # 豆瓣电影爬虫
├── templates/
│   └── index.html          # Web前端界面（带轮播和推荐功能）
├── movies_data.json        # 电影数据（自动生成，UTF-8编码）
├── requirements.txt        # Python依赖包
└── README.md              # 项目文档
```

## 依赖包

- `requests` - HTTP请求库
- `beautifulsoup4` - HTML解析库
- `google-generativeai` - Google Gemini AI SDK
- `flask` - Web框架

## 技术特点

- **智能数据管理**：自动检测数据日期，过期自动更新
- **防盗链处理**：使用 `no-referrer` meta标签绕过豆瓣图片防盗链
- **响应式轮播**：自适应不同屏幕尺寸（桌面5列，平板3列，手机2列）
- **优雅降级**：海报加载失败自动隐藏，不影响页面布局
- **多模型支持**：自动尝试多个Gemini模型（2.0-flash → 1.5-flash → gemini-pro）

## 注意事项

1. 爬虫会在每次请求详情页时延迟1秒，避免被反爬虫机制封禁
2. 需要有效的Gemini API密钥才能使用推荐功能
3. 所有数据文件使用UTF-8编码
4. 数据每天自动更新一次，确保电影信息最新
5. 首次运行会自动下载电影数据，需要约1-2分钟
