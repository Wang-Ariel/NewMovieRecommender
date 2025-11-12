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

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置API密钥

首次运行会自动创建 `config.json` 配置文件：

```bash
python app.py
```

然后编辑 `config.json`，填写您的 Gemini API 密钥：

```json
{
  "GEMINI_API_KEY": "your_api_key_here",
  "PORT": 5000,
  "DEBUG": true,
  "AUTO_UPDATE_DATA": true
}
```

**获取API密钥**: https://aistudio.google.com/apikey

**配置说明**:
- `GEMINI_API_KEY`: Google Gemini API密钥（必填）
- `PORT`: Web服务器端口（默认5000）
- `DEBUG`: 调试模式（开发时建议true）
- `AUTO_UPDATE_DATA`: 是否自动更新电影数据（建议true）

### 3. 启动应用

```bash
python app.py
```

应用会自动：
- ✅ 检查配置文件
- ✅ 首次运行自动爬取电影数据
- ✅ 每日自动更新数据（如果开启）
- ✅ 启动Web服务器

然后在浏览器打开: http://localhost:5000

## 使用指南

1. **浏览电影**: 首页显示电影海报轮播，点击海报可跳转豆瓣详情页
2. **获取推荐**: 在输入框描述您的电影喜好，例如：
   - "我喜欢科幻片，特别是有特效和动作场面的"
   - "我想看悬疑惊悚片"
   - "推荐一部高分剧情片"
3. **查看详情**: AI会推荐最合适的电影，展示：
   - 📝 推荐理由
   - 🖼️ 电影海报
   - ℹ️ 详细信息（导演、主演、类型、上映日期、评分、剧情简介）

## 项目结构

```
NewMovieRecommender/
├── app.py                    # Flask Web应用主程序
├── douban_scraper.py         # 豆瓣电影爬虫
├── config.example.json       # 配置文件示例
├── config.json              # 配置文件（自动生成，包含API密钥）
├── templates/
│   └── index.html            # Web前端界面
├── movies_data.json          # 电影数据（自动生成）
├── requirements.txt          # Python依赖包
└── README.md                # 项目文档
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

## 常见问题

**Q: 首次运行需要做什么？**
A: 只需运行 `python app.py`，首次会自动创建配置文件，填写API密钥后再次运行即可。

**Q: 电影数据多久更新一次？**
A: 默认每天自动检查并更新。可在 `config.json` 中设置 `AUTO_UPDATE_DATA: false` 关闭自动更新。

**Q: 如何手动更新电影数据？**
A: 运行 `python douban_scraper.py` 即可立即更新。

**Q: API密钥从哪里获取？**
A: 访问 https://aistudio.google.com/apikey 免费申请。

**Q: 可以修改端口吗？**
A: 可以，在 `config.json` 中修改 `PORT` 字段。

## 注意事项

1. `config.json` 包含敏感信息，不要提交到Git仓库
2. 爬虫会在每次请求详情页时延迟1秒，避免被封禁
3. 首次运行会自动下载电影数据，需要约1-2分钟
4. 建议使用Python 3.8+版本
