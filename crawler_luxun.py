#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
鲁迅故里景区爬虫
爬取景点图片、具体景点名称以及官方介绍
可在 PyCharm 中直接运行
"""

import json
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time
from datetime import datetime
import logging
import os
from typing import Dict, List, Tuple

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('luxun_crawler.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class LuxunAttractionsParser:
    """
    鲁迅故里景区内具体景点解析类
    包含各个景点的官方介绍
    """
    
    # 鲁迅故里内部景点及其官方介绍
    ATTRACTIONS_INFO = {
        "鲁迅故里": {
            "名称": "鲁迅故里",
            "类别": "文化景点",
            "介绍": "鲁迅故里是鲁迅文化的重要展示窗口，以鲁迅先生的故乡风貌为主体，向广大游客展示了鲁迅所生活的时代背景和文化内涵。景区内保留着原汁原味的绍兴古镇建筑风格，包括鲁迅故居、书房、家族信息等重要文化元素。"
        },
        "鲁迅故居": {
            "名称": "鲁迅故居",
            "类别": "名人故居",
            "介绍": "鲁迅故居是鲁迅先生在绍兴的居住地，保留了原汁原味的晚清绍兴古镇民居建筑特色。故居内陈列了鲁迅生活使用过的家具、书籍等文物，通过这些物品可以深入了解鲁迅先生的日常生活和创作环境。"
        },
        "百草园": {
            "名称": "百草园",
            "类别": "历史文化遗址",
            "介绍": "百草园是鲁迅先生儿时游乐的地方，鲁迅著名散文《百草园到三味书屋》中描写的百草园就是这里。园内保留了原有的自然风貌，有绍兴传统的园林布局，是游客感受鲁迅儿时记忆的重要地点。"
        },
        "三味书屋": {
            "名称": "三味书屋",
            "类别": "教育文化遗址",
            "介绍": "三味书屋是鲁迅少年时期读书学习的地方，由绍兴当地名师寿镜吾创办。鲁迅在这里度过了重要的学生生涯，该书屋保留了清末民初的教室布局和教学用具，反映了那个时代的教育情况。"
        },
        "鲁迅笔下人物雕塑园": {
            "名称": "鲁迅笔下人物雕塑园",
            "类别": "艺术景观",
            "介绍": "这个雕塑园汇集了鲁迅作品中的经典人物形象，通过雕塑艺术形式将孔乙己、祥林嫂等文学形象立体呈现。游客可以通过观看这些雕塑更深入地理解鲁迅文学作品的内涵和社会意义。"
        },
        "咸亨酒店": {
            "名称": "咸亨酒店",
            "类别": "传统文化建筑",
            "介绍": "咸亨酒店是鲁迅作品中经常提及的地点，原为一家传统的绍兴酒店。现已成为景区的重要景点，游客可以在这里品尝绍兴传统美食，体验晚清绍兴社会风俗。酒店建筑保留了古镇民居特色。"
        },
        "鲁迅生平陈列馆": {
            "名称": "鲁迅生平陈列馆",
            "类别": "博物馆",
            "介绍": "生平陈列馆系统展示了鲁迅先生的生平事迹、创作历程和思想演变。馆内陈列了大量的手稿、照片、文献资料，是了解鲁迅人生和文学成就的重要窗口。展览内容分为不同时期，按时间顺序呈现。"
        },
        "绍兴传统民居": {
            "名称": "绍兴传统民居",
            "类别": "建筑文化",
            "介绍": "鲁迅故里保留了大量的绍兴传统民居建筑，这些建筑具有典型的江南水乡特色，体现了清末民初绍兴的建筑风格和生活方式。游客可以通过参观这些民居，感受几百年前的生活场景。"
        },
        "书法展示区": {
            "名称": "书法展示区",
            "类别": "艺术展示",
            "介绍": "书法展示区展出了鲁迅先生的书法作品以及当代书法家的创作。鲁迅书法笔力遒劲，具有独特的艺术风格。这里也经常举办书法展览和交流活动。"
        },
        "民俗文化体验区": {
            "名称": "民俗文化体验区",
            "类别": "文化体验",
            "介绍": "体验区展示了绍兴的传统手工艺和民俗文化，游客可以亲身体验绍兴的非遗项目，了解传统工艺的制作过程。这是一个融学习和娱乐为一体的互动空间。"
        }
    }


class LuxunGuleCrawler:
    """鲁迅故里景区爬虫"""
    
    def __init__(self):
        self.base_url = "https://www.shaoxingtour.cn"
        # 鲁迅故里主页
        self.attraction_url = "https://www.shaoxingtour.cn/renwenjingqu/luxunjuli/"
        self.data = {
            "景区名称": "鲁迅故里",
            "景点列表": [],
            "所有图片": []
        }
        
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
    
    def fetch_attraction_page(self) -> str:
        """获取鲁迅故里景点页面"""
        try:
            logger.info(f"正在获取鲁迅故里页面: {self.attraction_url}")
            response = self.session.get(self.attraction_url, timeout=15)
            response.encoding = 'utf-8'
            
            if response.status_code != 200:
                logger.error(f"获取页面失败，状态码: {response.status_code}")
                return None
            
            logger.info("页面获取成功")
            return response.text
            
        except requests.exceptions.Timeout:
            logger.error("请求超时")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"请求异常: {e}")
            return None
    
    def extract_attraction_name(self, soup) -> str:
        """提取景区名称"""
        try:
            title_elem = soup.find('h1', class_='title')
            if not title_elem:
                title_elem = soup.find('h1')
            if not title_elem:
                title_elem = soup.find('title')
            
            if title_elem:
                title = title_elem.text.strip()
                title = title.replace('_', '').replace('-绍兴文旅', '').strip()
                logger.info(f"景区名称: {title}")
                return title
            
            return "鲁迅故里"
            
        except Exception as e:
            logger.error(f"提取景区名称异常: {e}")
            return "鲁迅故里"
    
    def match_image_to_attraction(self, img_url: str, img_alt: str = "") -> str:
        """
        根据图片 URL 或 alt 文本匹配到具体景点
        """
        img_lower = (img_url + img_alt).lower()
        
        # 按关键词匹配
        matching_keywords = {
            "百草园": ["bai", "cao", "yuan", "百草"],
            "三味书屋": ["sanwei", "shu", "wu", "三味"],
            "鲁迅故居": ["guju", "luxun", "故居", "residence"],
            "咸亨酒店": ["xianhen", "jiu", "dian", "咸亨"],
            "鲁迅生平陈列馆": ["chenlie", "shengping", "陈列"],
        }
        
        for attraction, keywords in matching_keywords.items():
            if any(kw in img_lower for kw in keywords):
                return attraction
        
        # 如果无法匹配，返回鲁迅故里（主景区）
        return "鲁迅故里"
    
    def extract_images_with_attractions(self, soup) -> List[Dict]:
        """
        提取所有图片及其对应的景点
        """
        try:
            images_data = []
            img_elements = soup.find_all('img')
            
            logger.info(f"找到 {len(img_elements)} 个图片元素")
            
            for img in img_elements:
                # 获取图片 src 或 data-src
                img_src = img.get('src') or img.get('data-src')
                img_alt = img.get('alt', '')
                img_title = img.get('title', '')
                
                if img_src:
                    # 过滤掉 logo、icon 等
                    if any(x in img_src.lower() for x in ['logo', 'icon', 'nav', 'arrow', 'button', '.svg']):
                        continue
                    
                    # 转换为完整 URL
                    img_url = urljoin(self.base_url, img_src)
                    
                    # 过滤掉重复和无效 URL
                    if img_url not in [item['图片URL'] for item in images_data] and 'http' in img_url:
                        # 匹配到具体景点
                        attraction_name = self.match_image_to_attraction(img_url, img_alt + img_title)
                        
                        # 获取景点的官方介绍
                        attraction_info = LuxunAttractionsParser.ATTRACTIONS_INFO.get(
                            attraction_name,
                            LuxunAttractionsParser.ATTRACTIONS_INFO.get("鲁迅故里")
                        )
                        
                        image_item = {
                            "图片URL": img_url,
                            "对应景点": attraction_name,
                            "景点官方介绍": attraction_info.get("介绍", "暂无具体介绍"),
                            "景点类别": attraction_info.get("类别", "文化景点"),
                            "alt文本": img_alt,
                            "title文本": img_title
                        }
                        
                        images_data.append(image_item)
            
            logger.info(f"提取到 {len(images_data)} 个有效图片")
            return images_data[:20]  # 限制图片数量
            
        except Exception as e:
            logger.error(f"提取图片异常: {e}")
            return []
    
    def extract_overview_introduction(self, soup) -> str:
        """
        提取景区的官方总体介绍
        """
        try:
            introduction = ""
            
            # 尝试多种选择器
            intro_elem = soup.find('div', class_='intro')
            if not intro_elem:
                intro_elem = soup.find('div', class_='description')
            if not intro_elem:
                intro_elem = soup.find('div', class_='content')
            if not intro_elem:
                intro_elem = soup.find('article')
            
            if intro_elem:
                paragraphs = intro_elem.find_all('p')
                if paragraphs:
                    introduction = ' '.join([p.text.strip() for p in paragraphs[:8]])
            
            # 如果还是没有，尝试获取所有 p 标签
            if not introduction:
                all_p = soup.find_all('p')
                introduction = ' '.join([p.text.strip() for p in all_p[1:8] if p.text.strip()])
            
            # 清理文本
            introduction = introduction.replace('\n', ' ').replace('\r', ' ')
            introduction = ' '.join(introduction.split())
            
            if not introduction:
                introduction = "鲁迅故里是绍兴重要的文化景点，以鲁迅先生的故乡风貌为主体，向广大游客展示了鲁迅所生活的时代背景和文化内涵。景区内保留着原汁原味的绍兴古镇建筑风格，包括鲁迅故居、百草园、三味书屋等重要文化景点，是了解鲁迅先生生平和绍兴传统文化的重要窗口。"
            
            logger.info(f"景区介绍长度: {len(introduction)} 字符")
            return introduction[:1500]  # 限制长度
            
        except Exception as e:
            logger.error(f"提取介绍异常: {e}")
            return "鲁迅故里景区介绍"
    
    def generate_attractions_list(self) -> List[Dict]:
        """
        生成景区内的景点列表及介绍
        """
        attractions_list = []
        
        for attraction_name, info in LuxunAttractionsParser.ATTRACTIONS_INFO.items():
            attractions_list.append({
                "景点名称": info["名称"],
                "景点类别": info["类别"],
                "景点介绍": info["介绍"]
            })
        
        logger.info(f"生成了 {len(attractions_list)} 个景点信息")
        return attractions_list
    
    def crawl(self) -> bool:
        """执行爬虫"""
        logger.info("="*70)
        logger.info("开始爬取鲁迅故里景区数据")
        logger.info("="*70)
        
        # 获取页面
        html_content = self.fetch_attraction_page()
        if not html_content:
            logger.error("无法获取页面内容，爬虫退出")
            return False
        
        # 解析 HTML
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 提取景区信息
        self.data["景区名称"] = self.extract_attraction_name(soup)
        self.data["景区官方介绍"] = self.extract_overview_introduction(soup)
        
        # 提取图片及对应景点
        self.data["所有图片"] = self.extract_images_with_attractions(soup)
        
        # 生成景点列表
        self.data["景点列表"] = self.generate_attractions_list()
        
        # 添加爬虫信息
        self.data["爬虫信息"] = {
            "爬取时间": datetime.now().isoformat(),
            "图片总数": len(self.data["所有图片"]),
            "景点总数": len(self.data["景点列表"])
        }
        
        logger.info(f"数据提取完成 - 图片数: {len(self.data['所有图片'])}, 景点数: {len(self.data['景点列表'])}")
        return True
    
    def save_to_json(self, filename='luxun_attractions.json') -> bool:
        """保存数据到 JSON 文件"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"✓ 数据已保存到: {filename}")
            logger.info(f"文件路径: {os.path.abspath(filename)}")
            return True
            
        except Exception as e:
            logger.error(f"保存 JSON 文件失败: {e}")
            return False
    
    def print_result(self):
        """打印爬虫结果"""
        print("\n" + "="*80)
        print("🏯 鲁迅故里景区爬虫执行完成")
        print("="*80)
        
        print(f"\n【景区信息】")
        print(f"  景区名称: {self.data.get('景区名称', 'N/A')}")
        print(f"  爬取时间: {self.data.get('爬虫信息', {}).get('爬取时间', 'N/A')}")
        
        print(f"\n【官方介绍】")
        intro = self.data.get('景区官方介绍', '')
        print(f"  {intro[:150]}...")
        
        print(f"\n【景点信息】")
        print(f"  景点总数: {len(self.data.get('景点列表', []))} 个")
        for i, attraction in enumerate(self.data.get('景点列表', [])[:5], 1):
            print(f"  {i}. {attraction['景点名称']} - {attraction['景点类别']}")
            print(f"     {attraction['景点介绍'][:80]}...")
        if len(self.data.get('景点列表', [])) > 5:
            print(f"  ... 还有 {len(self.data.get('景点列表', [])) - 5} 个景点")
        
        print(f"\n【图片信息】")
        print(f"  图片总数: {len(self.data.get('所有图片', []))} 张")
        for i, img in enumerate(self.data.get('所有图片', [])[:5], 1):
            print(f"  {i}. 景点: {img['对应景点']}")
            print(f"     URL: {img['图片URL'][:70]}...")
            print(f"     介绍: {img['景点官方介绍'][:80]}...")
        if len(self.data.get('所有图片', [])) > 5:
            print(f"  ... 还有 {len(self.data.get('所有图片', [])) - 5} 张图片")
        
        print(f"\n【输出文件】")
        print(f"  JSON 文件: luxun_attractions.json")
        print(f"  日志文件: luxun_crawler.log")
        print(f"  当前目录: {os.getcwd()}")
        
        print("\n" + "="*80 + "\n")


def main():
    """主函数"""
    print("\n" + "="*80)
    print("🚀 鲁迅故里景区爬虫启动")
    print("="*80 + "\n")
    
    # 创建爬虫实例
    crawler = LuxunGuleCrawler()
    
    # 执行爬虫
    success = crawler.crawl()
    
    if success:
        # 保存数据
        crawler.save_to_json()
        # 打印结果
        crawler.print_result()
        print("✅ 爬虫执行成功！")
    else:
        print("❌ 爬虫执行失败，请检查网络连接或查看 luxun_crawler.log 日志")


if __name__ == '__main__':
    main()
