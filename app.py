#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Movie Recommender Web Application
电影推荐系统网页版
"""

from flask import Flask, render_template, request, jsonify
import json
import os
import google.generativeai as genai
import re
from datetime import datetime
import subprocess
import shutil
import sys

app = Flask(__name__)

# 全局配置
CONFIG = {
    'GEMINI_API_KEY': None,
    'PORT': 5000,
    'DEBUG': True,
    'AUTO_UPDATE_DATA': True
}

def load_config():
    """加载配置文件"""
    config_file = 'config.json'
    example_file = 'config.example.json'
    
    # 如果配置文件不存在，从示例文件创建
    if not os.path.exists(config_file):
        if os.path.exists(example_file):
            print("⚠️  未找到 config.json，正在从示例文件创建...")
            shutil.copy(example_file, config_file)
            print(f"✅ 已创建 {config_file}")
            print(f"📝 请编辑 {config_file} 文件，填写您的 GEMINI_API_KEY")
            print(f"   然后重新运行: python app.py")
            sys.exit(0)
        else:
            print("❌ 未找到配置文件，也未找到示例文件")
            sys.exit(1)
    
    # 读取配置
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            user_config = json.load(f)
            CONFIG.update(user_config)
        
        # 验证API密钥
        if not CONFIG['GEMINI_API_KEY'] or CONFIG['GEMINI_API_KEY'] == 'your_api_key_here':
            print("❌ 请在 config.json 中设置有效的 GEMINI_API_KEY")
            print("   获取API密钥: https://aistudio.google.com/apikey")
            sys.exit(1)
        
        print("✅ 配置加载成功")
        return True
    except Exception as e:
        print(f"❌ 加载配置文件失败: {e}")
        sys.exit(1)

def is_data_fresh():
    """检查电影数据是否是今天的"""
    json_file = 'movies_data.json'
    
    if not os.path.exists(json_file):
        return False
    
    # 获取文件的修改时间
    file_mtime = os.path.getmtime(json_file)
    file_date = datetime.fromtimestamp(file_mtime).date()
    
    # 比较是否是今天
    today = datetime.now().date()
    
    return file_date == today

def refresh_movie_data():
    """重新爬取电影数据"""
    print("检测到电影数据已过期，正在重新爬取...")
    try:
        # 调用爬虫脚本
        result = subprocess.run(
            ['python', 'douban_scraper.py'],
            capture_output=True,
            text=True,
            encoding='utf-8',
            timeout=120  # 2分钟超时
        )
        
        if result.returncode == 0:
            print("✅ 电影数据更新成功！")
            return True
        else:
            print(f"❌ 爬取失败: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print("❌ 爬取超时")
        return False
    except Exception as e:
        print(f"❌ 爬取出错: {e}")
        return False

def load_movies():
    """加载电影数据，如果数据过期或不存在则自动更新"""
    # 检查数据是否存在且新鲜
    if CONFIG['AUTO_UPDATE_DATA'] and not is_data_fresh():
        print("准备更新电影数据...")
        refresh_movie_data()
    elif not os.path.exists('movies_data.json'):
        print("首次运行，正在获取电影数据...")
        refresh_movie_data()
    
    try:
        with open('movies_data.json', 'r', encoding='utf-8') as f:
            movies = json.load(f)
        
        # 显示数据日期
        if os.path.exists('movies_data.json'):
            file_mtime = os.path.getmtime('movies_data.json')
            file_date = datetime.fromtimestamp(file_mtime).strftime('%Y-%m-%d %H:%M:%S')
            print(f"加载电影数据: {len(movies)} 部 (更新时间: {file_date})")
        
        return movies
    except Exception as e:
        print(f"加载电影数据失败: {e}")
        return []

def configure_gemini():
    """配置Gemini API"""
    # 优先使用配置文件中的API密钥
    api_key = CONFIG['GEMINI_API_KEY'] or os.environ.get('GEMINI_API_KEY')
    
    if not api_key:
        return None
    
    try:
        genai.configure(api_key=api_key)
        models_to_try = [
            'gemini-2.0-flash',
            'gemini-1.5-flash',
            'gemini-1.5-flash-latest',
            'gemini-pro'
        ]
        
        for model_name in models_to_try:
            try:
                model = genai.GenerativeModel(model_name)
                return model
            except:
                continue
        
        model = genai.GenerativeModel('gemini-2.0-flash')
        return model
    except Exception as e:
        print(f"配置Gemini API失败: {e}")
        return None

def get_recommendation(model, movies, user_preference):
    """使用Gemini获取电影推荐"""
    movies_text = "以下是当前正在热映的电影列表：\n\n"
    for movie in movies:
        movies_text += f"【{movie['序号']}】{movie['片名']}\n"
        movies_text += f"  导演：{movie['导演']}\n"
        movies_text += f"  主演：{movie['主演']}\n"
        movies_text += f"  类型：{movie['类型']}\n"
        movies_text += f"  上映日期：{movie['上映日期']}\n"
        movies_text += f"  评分：{movie['评分']}\n"
        movies_text += f"  剧情简介：{movie['剧情简介']}\n\n"
    
    prompt = f"""{movies_text}

用户的喜好：{user_preference}

请根据用户的喜好，从以上电影列表中推荐一部最合适的电影。

要求：
1. 只推荐一部电影
2. 详细说明推荐理由，解释为什么这部电影符合用户的喜好
3. 用中文回答
4. 回答格式：
   推荐电影：【电影名称】
   推荐理由：【详细的推荐理由】
"""
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"推荐失败: {str(e)}"

def extract_movie_name(recommendation_text):
    """从推荐文本中提取电影名称"""
    # 尝试匹配"推荐电影：【电影名】"或"推荐电影：电影名"等格式
    patterns = [
        r'推荐电影[：:]\s*[【\[]?([^】\]\n]+)[】\]]?',
        r'推荐.*?[《]([^》]+)[》]',
        r'推荐的电影是[：:]?\s*[《【\[]?([^》】\]\n]+)[》】\]]?',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, recommendation_text)
        if match:
            return match.group(1).strip()
    
    return None

def find_movie_info(movies, movie_name):
    """根据电影名查找完整的电影信息"""
    if not movie_name:
        return None
    
    # 清理电影名称
    movie_name_clean = movie_name.strip().replace('《', '').replace('》', '')
    
    # 精确匹配
    for movie in movies:
        if movie['片名'] == movie_name_clean:
            return movie
    
    # 模糊匹配
    for movie in movies:
        if movie_name_clean in movie['片名'] or movie['片名'] in movie_name_clean:
            return movie
    
    return None

@app.route('/')
def index():
    """首页"""
    return render_template('index.html')

@app.route('/api/recommend', methods=['POST'])
def recommend():
    """处理推荐请求"""
    data = request.get_json()
    user_preference = data.get('preference', '').strip()
    
    if not user_preference:
        return jsonify({
            'success': False,
            'error': '请输入您的电影喜好'
        })
    
    # 加载电影数据
    movies = load_movies()
    if not movies:
        return jsonify({
            'success': False,
            'error': '无法加载电影数据'
        })
    
    # 配置Gemini
    model = configure_gemini()
    if not model:
        return jsonify({
            'success': False,
            'error': '未配置GEMINI_API_KEY环境变量'
        })
    
    # 获取推荐
    recommendation_text = get_recommendation(model, movies, user_preference)
    
    # 提取推荐的电影名称
    movie_name = extract_movie_name(recommendation_text)
    
    # 查找电影详细信息
    movie_info = find_movie_info(movies, movie_name)
    
    return jsonify({
        'success': True,
        'recommendation': recommendation_text,
        'movie_info': movie_info
    })

@app.route('/api/movies')
def get_movies():
    """获取所有电影列表"""
    movies = load_movies()
    
    # 获取数据更新时间
    update_time = None
    if os.path.exists('movies_data.json'):
        file_mtime = os.path.getmtime('movies_data.json')
        update_time = datetime.fromtimestamp(file_mtime).strftime('%Y-%m-%d %H:%M')
    
    return jsonify({
        'success': True,
        'movies': movies,
        'update_time': update_time
    })

if __name__ == '__main__':
    print("="*80)
    print("🎬 豆瓣电影推荐系统")
    print("="*80)
    
    # 加载配置
    load_config()
    
    # 显示配置信息
    print(f"\n⚙️  配置信息:")
    print(f"   端口: {CONFIG['PORT']}")
    print(f"   调试模式: {CONFIG['DEBUG']}")
    print(f"   自动更新: {CONFIG['AUTO_UPDATE_DATA']}")
    
    # 启动服务器
    print(f"\n🚀 启动Web服务器...")
    print(f"   本地访问: http://127.0.0.1:{CONFIG['PORT']}")
    print(f"   局域网访问: http://0.0.0.0:{CONFIG['PORT']}")
    print("\n按 Ctrl+C 停止服务器")
    print("="*80 + "\n")
    
    app.run(
        debug=CONFIG['DEBUG'], 
        host='0.0.0.0', 
        port=CONFIG['PORT']
    )
