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

app = Flask(__name__)

def load_movies():
    """加载电影数据"""
    try:
        with open('movies_data.json', 'r', encoding='utf-8') as f:
            movies = json.load(f)
        return movies
    except Exception as e:
        print(f"加载电影数据失败: {e}")
        return []

def configure_gemini():
    """配置Gemini API"""
    api_key = os.environ.get('GEMINI_API_KEY')
    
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
        
        model = genai.GenerativeModel('gemini-1.5-flash')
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
    return jsonify({
        'success': True,
        'movies': movies
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
