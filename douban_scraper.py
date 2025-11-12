#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Douban Movie Scraper
爬取豆瓣电影正在热映页面，提取前20部电影信息
包括：片名、导演、主演、类型、上映日期、评分、剧情简介
"""

import requests
import json
from bs4 import BeautifulSoup
import time
import re

def get_movie_details(movie_url, headers, session):
    """获取电影详细信息（类型、剧情简介、上映日期）"""
    try:
        time.sleep(1)  # 延迟请求，避免被封
        response = session.get(movie_url, headers=headers, timeout=15)
        response.raise_for_status()
        response.encoding = 'utf-8'
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        genre = ''
        summary = ''
        release_date = ''
        
        # 首先尝试从JSON-LD结构化数据中获取
        script_tag = soup.find('script', type='application/ld+json')
        if script_tag:
            try:
                movie_data = json.loads(script_tag.string)
                # 获取类型
                if 'genre' in movie_data:
                    if isinstance(movie_data['genre'], list):
                        genre = ' / '.join(movie_data['genre'])
                    else:
                        genre = movie_data['genre']
                # 获取剧情简介
                if 'description' in movie_data:
                    summary = movie_data['description']
                # 获取上映日期
                if 'datePublished' in movie_data:
                    release_date = movie_data['datePublished']
            except:
                pass
        
        # 如果JSON-LD没有获取到，尝试从HTML中提取
        if not genre:
            genre_elem = soup.select_one('#info')
            if genre_elem:
                genre_text = genre_elem.get_text()
                genre_match = re.search(r'类型:(.*?)(?:\n|制片国家)', genre_text)
                if genre_match:
                    genre = genre_match.group(1).strip()
        
        if not summary:
            # 尝试多种方式获取剧情简介
            summary_elem = soup.select_one('#link-report span[property="v:summary"]')
            if summary_elem:
                summary = summary_elem.get_text(strip=True)
            elif soup.select_one('#link-report .all.hidden'):
                summary_elem = soup.select_one('#link-report .all.hidden')
                summary = summary_elem.get_text(strip=True)
            elif soup.select_one('#link-report'):
                summary_elem = soup.select_one('#link-report')
                summary = summary_elem.get_text(strip=True).replace('(展开)', '').strip()
        
        # 从HTML中提取完整的上映日期信息（包含所有地区）
        # 优先从HTML获取，因为它包含更完整的信息
        info_elem = soup.select_one('#info')
        if info_elem:
            info_text = info_elem.get_text()
            # 提取上映日期（可能包含多个地区）
            date_match = re.search(r'上映日期:\s*([^\n]+?)(?:\n|语言:|片长:|又名:|IMDb:)', info_text, re.DOTALL)
            if date_match:
                release_date = date_match.group(1).strip()
        
        return genre, summary, release_date
        
    except Exception as e:
        print(f"  ⚠ 获取详情失败: {e}")
        return '', ''

def get_douban_movies():
    """获取豆瓣正在热映的电影信息"""
    url = "https://movie.douban.com/cinema/nowplaying/beijing/"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Referer': 'https://movie.douban.com/'
    }
    
    try:
        print("正在获取豆瓣电影数据...")
        session = requests.Session()
        response = session.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        response.encoding = 'utf-8'
        
        # 保存页面源码
        with open('douban_movies.html', 'w', encoding='utf-8') as f:
            f.write(response.text)
        
        # 解析HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        movies = []
        
        # 获取正在热映的电影
        nowplaying_items = soup.select('#nowplaying .list-item')
        print(f"找到 {len(nowplaying_items)} 部正在热映的电影")
        
        for i, item in enumerate(nowplaying_items[:20], 1):  # 限制前20部
            try:
                print(f"正在处理第 {i} 部电影...")
                
                # 基本信息
                title = item.get('data-title', '')
                score = item.get('data-score', '暂无评分')
                director = item.get('data-director', '')
                actors = item.get('data-actors', '')
                
                # 获取海报图片
                poster_url = ''
                img = item.select_one('img')
                if img:
                    poster_url = img.get('src', '')
                
                # 获取电影详情页链接
                movie_url = ''
                link = item.select_one('a[href*="/subject/"]')
                if link:
                    movie_url = link.get('href', '')
                
                # 获取类型、剧情简介和上映日期
                genre = ''
                summary = ''
                release_date = ''
                if movie_url:
                    genre, summary, release_date = get_movie_details(movie_url, headers, session)
                
                movie = {
                    '序号': i,
                    '片名': title,
                    '导演': director,
                    '主演': actors,
                    '类型': genre,
                    '上映日期': release_date,
                    '评分': score,
                    '剧情简介': summary,
                    '海报': poster_url,
                    '豆瓣链接': movie_url
                }
                
                movies.append(movie)
                print(f"  ✓ {title} - 评分: {score}")
                
            except Exception as e:
                print(f"解析电影信息时出错: {e}")
                continue
        
        # 保存为JSON文件，使用UTF-8编码
        with open('movies_data.json', 'w', encoding='utf-8') as f:
            json.dump(movies, f, ensure_ascii=False, indent=2)
        
        print(f"\n成功爬取 {len(movies)} 部电影信息")
        print("数据已保存到 movies_data.json (UTF-8编码)")
        print("页面源码已保存到 douban_movies.html")
        
        return movies
        
    except Exception as e:
        print(f"获取数据失败: {e}")
        return []

def display_movies(movies):
    """显示电影信息"""
    if not movies:
        print("没有获取到电影数据")
        return
    
    print("\n" + "="*80)
    print("豆瓣正在热映电影信息（前20部）")
    print("="*80)
    
    for movie in movies:
        print(f"\n【{movie['序号']}】{movie['片名']}")
        print(f"  导演：{movie['导演']}")
        print(f"  主演：{movie['主演']}")
        print(f"  类型：{movie['类型']}")
        print(f"  上映日期：{movie['上映日期']}")
        print(f"  评分：{movie['评分']}")
        print(f"  剧情简介：{movie['剧情简介'][:100]}{'...' if len(movie['剧情简介']) > 100 else ''}")

if __name__ == "__main__":
    movies = get_douban_movies()
    display_movies(movies)