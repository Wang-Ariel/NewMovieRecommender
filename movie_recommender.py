#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Movie Recommender using Gemini AI
根据用户喜好使用Gemini AI推荐电影
"""

import json
import os
import google.generativeai as genai
import sys

def load_movies():
    """加载电影数据"""
    try:
        with open('movies_data.json', 'r', encoding='utf-8') as f:
            movies = json.load(f)
        return movies
    except FileNotFoundError:
        print("错误：找不到 movies_data.json 文件")
        print("请先运行 douban_scraper.py 获取电影数据")
        return None
    except Exception as e:
        print(f"加载电影数据失败: {e}")
        return None

def configure_gemini():
    """配置Gemini API"""
    # 从环境变量获取API密钥
    api_key = os.environ.get('GEMINI_API_KEY')
    
    if not api_key:
        print("错误：未找到 GEMINI_API_KEY 环境变量")
        print("请设置环境变量：$env:GEMINI_API_KEY='your_api_key'")
        return None
    
    try:
        genai.configure(api_key=api_key)
        # 尝试使用不同的模型，按优先级排序
        models_to_try = [
            'gemini-2.0-flash-exp',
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
        
        # 如果所有模型都失败，返回默认模型
        model = genai.GenerativeModel('gemini-1.5-flash')
        return model
    except Exception as e:
        print(f"配置Gemini API失败: {e}")
        return None

def get_recommendation(model, movies, user_preference):
    """使用Gemini获取电影推荐"""
    # 构建电影列表文本
    movies_text = "以下是当前正在热映的电影列表：\n\n"
    for movie in movies:
        movies_text += f"【{movie['序号']}】{movie['片名']}\n"
        movies_text += f"  导演：{movie['导演']}\n"
        movies_text += f"  主演：{movie['主演']}\n"
        movies_text += f"  类型：{movie['类型']}\n"
        movies_text += f"  上映日期：{movie['上映日期']}\n"
        movies_text += f"  评分：{movie['评分']}\n"
        movies_text += f"  剧情简介：{movie['剧情简介']}\n\n"
    
    # 构建提示词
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
        print("\n正在分析您的喜好并生成推荐...")
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg or "quota" in error_msg.lower():
            print(f"\n❌ API配额已用完或达到速率限制")
            print("请稍后重试，或考虑升级API计划")
            print("详情：https://ai.google.dev/gemini-api/docs/rate-limits")
        elif "403" in error_msg:
            print(f"\n❌ API密钥无效或无权限")
            print("请检查您的GEMINI_API_KEY环境变量")
        else:
            print(f"\n❌ 生成推荐失败: {error_msg}")
        return None

def main():
    """主函数"""
    print("="*80)
    print("电影推荐系统 - 基于Gemini AI")
    print("="*80)
    
    # 加载电影数据
    movies = load_movies()
    if not movies:
        return
    
    print(f"\n已加载 {len(movies)} 部电影信息")
    
    # 配置Gemini
    model = configure_gemini()
    if not model:
        return
    
    print(f"\n✅ 配置Gemini API成功！使用模型：{model.model_name}")
    
    # 获取用户输入
    if len(sys.argv) > 1:
        # 从命令行参数获取
        user_preference = ' '.join(sys.argv[1:])
    else:
        # 交互式输入
        print("\n请描述您喜欢的电影类型或风格：")
        print("例如：我喜欢科幻片，特别是有特效和动作场面的")
        print("     我想看悬疑惊悚片")
        print("     我喜欢有深度的剧情片")
        user_preference = input("\n您的喜好：").strip()
    
    if not user_preference:
        print("错误：请输入您的电影喜好")
        return
    
    print(f"\n您的喜好：{user_preference}")
    
    # 获取推荐
    recommendation = get_recommendation(model, movies, user_preference)
    
    if recommendation:
        print("\n" + "="*80)
        print("AI 推荐结果")
        print("="*80)
        print(recommendation)
        print("="*80)
    else:
        print("获取推荐失败")

if __name__ == "__main__":
    main()
