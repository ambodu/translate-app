#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
App Store 评论爬取脚本
支持爬取指定APP的用户评论并导出为Excel和JSON格式
"""

import requests
import json
import time
import pandas as pd
from datetime import datetime
from typing import List, Dict
import argparse


class AppStoreReviewFetcher:
    """App Store评论获取器"""

    def __init__(self, app_id: str, country: str = 'cn'):
        """
        初始化
        :param app_id: APP在App Store的ID
        :param country: 国家代码，默认'cn'中国
        """
        self.app_id = app_id
        self.country = country
        self.base_url = f"https://itunes.apple.com/{country}/rss/customerreviews/id={app_id}/sortBy=mostRecent/json"
        self.all_reviews = []

    def fetch_reviews(self, max_pages: int = 10) -> List[Dict]:
        """
        获取评论
        :param max_pages: 最大页数，每页50条
        :return: 评论列表
        """
        print(f"开始爬取 APP ID: {self.app_id} 的评论...")

        page = 1
        while page <= max_pages:
            try:
                url = f"{self.base_url}&page={page}"
                print(f"正在爬取第 {page}/{max_pages} 页...")

                response = requests.get(url, timeout=10)
                response.raise_for_status()

                data = response.json()

                # 检查是否有评论
                if 'feed' not in data or 'entry' not in data['feed']:
                    print(f"第 {page} 页没有更多评论")
                    break

                entries = data['feed']['entry']

                # 过滤掉第一条（通常是APP信息）
                if page == 1 and len(entries) > 0:
                    entries = entries[1:]

                for entry in entries:
                    review = self._parse_review(entry)
                    if review:
                        self.all_reviews.append(review)

                print(f"第 {page} 页爬取完成，获取 {len(entries)} 条评论")

                # 检查是否还有更多页
                if len(entries) < 50:
                    print("已到达最后一页")
                    break

                page += 1
                time.sleep(1)  # 避免请求过快

            except requests.RequestException as e:
                print(f"请求失败: {e}")
                break
            except Exception as e:
                print(f"解析失败: {e}")
                break

        print(f"\n爬取完成！共获取 {len(self.all_reviews)} 条评论")
        return self.all_reviews

    def _parse_review(self, entry: Dict) -> Dict:
        """
        解析单条评论
        :param entry: 原始评论数据
        :return: 格式化的评论数据
        """
        try:
            review = {
                'id': entry.get('id', {}).get('label', ''),
                'title': entry.get('title', {}).get('label', ''),
                'content': entry.get('content', {}).get('label', ''),
                'rating': int(entry.get('im:rating', {}).get('label', 0)),
                'author': entry.get('author', {}).get('name', {}).get('label', ''),
                'version': entry.get('im:version', {}).get('label', ''),
                'date': entry.get('updated', {}).get('label', ''),
            }
            return review
        except Exception as e:
            print(f"解析评论失败: {e}")
            return None

    def save_to_excel(self, filename: str = None):
        """
        保存为Excel文件
        :param filename: 文件名，默认为 reviews_[app_id]_[timestamp].xlsx
        """
        if not self.all_reviews:
            print("没有评论数据可保存")
            return

        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"reviews_{self.app_id}_{timestamp}.xlsx"

        df = pd.DataFrame(self.all_reviews)
        df.to_excel(filename, index=False, engine='openpyxl')
        print(f"✅ Excel文件已保存: {filename}")

    def save_to_json(self, filename: str = None):
        """
        保存为JSON文件
        :param filename: 文件名，默认为 reviews_[app_id]_[timestamp].json
        """
        if not self.all_reviews:
            print("没有评论数据可保存")
            return

        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"reviews_{self.app_id}_{timestamp}.json"

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.all_reviews, f, ensure_ascii=False, indent=2)
        print(f"✅ JSON文件已保存: {filename}")

    def print_summary(self):
        """打印评论摘要统计"""
        if not self.all_reviews:
            print("没有评论数据")
            return

        df = pd.DataFrame(self.all_reviews)

        print("\n" + "="*50)
        print("📊 评论统计摘要")
        print("="*50)
        print(f"总评论数: {len(self.all_reviews)}")
        print(f"\n评分分布:")
        rating_counts = df['rating'].value_counts().sort_index(ascending=False)
        for rating, count in rating_counts.items():
            percentage = (count / len(self.all_reviews)) * 100
            print(f"  {rating}星: {count} 条 ({percentage:.1f}%)")

        print(f"\n平均评分: {df['rating'].mean():.2f}")

        # 低分评论示例
        low_ratings = df[df['rating'] <= 2].head(5)
        if not low_ratings.empty:
            print(f"\n⚠️ 低分评论示例（1-2星）:")
            for idx, review in low_ratings.iterrows():
                print(f"\n  [{review['rating']}星] {review['title']}")
                print(f"  {review['content'][:100]}...")


# 预设的竞品APP ID
COMPETITOR_APPS = {
    'momo': {
        'id': '1292809498',
        'name': '墨墨背单词'
    },
    'bbdc': {
        'id': '698570469',
        'name': '不背单词'
    },
    'baicizhan': {
        'id': '531575746',
        'name': '百词斩'
    },
    'shanbay': {
        'id': '527277681',
        'name': '扇贝单词'
    },
    'youdao': {
        'id': '491854842',
        'name': '有道词典'
    }
}


def main():
    parser = argparse.ArgumentParser(description='App Store 评论爬取工具')
    parser.add_argument('--app', type=str, choices=list(COMPETITOR_APPS.keys()) + ['custom'],
                       default='momo', help='选择要爬取的APP（默认: momo墨墨背单词）')
    parser.add_argument('--app-id', type=str, help='自定义APP ID（当--app=custom时使用）')
    parser.add_argument('--pages', type=int, default=10, help='爬取页数（默认: 10页，约500条评论）')
    parser.add_argument('--country', type=str, default='cn', help='国家代码（默认: cn中国）')
    parser.add_argument('--output', type=str, choices=['excel', 'json', 'both'], default='both',
                       help='输出格式（默认: both）')

    args = parser.parse_args()

    # 确定APP ID
    if args.app == 'custom':
        if not args.app_id:
            print("错误: 使用custom时必须提供--app-id参数")
            return
        app_id = args.app_id
        app_name = f"APP_{app_id}"
    else:
        app_info = COMPETITOR_APPS[args.app]
        app_id = app_info['id']
        app_name = app_info['name']

    print(f"\n开始爬取: {app_name} (ID: {app_id})")
    print("="*50)

    # 创建爬虫实例
    fetcher = AppStoreReviewFetcher(app_id, args.country)

    # 获取评论
    reviews = fetcher.fetch_reviews(max_pages=args.pages)

    if not reviews:
        print("未获取到评论数据")
        return

    # 打印统计摘要
    fetcher.print_summary()

    # 保存数据
    print("\n" + "="*50)
    print("💾 保存数据...")
    print("="*50)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    base_filename = f"reviews_{args.app}_{timestamp}"

    if args.output in ['excel', 'both']:
        fetcher.save_to_excel(f"{base_filename}.xlsx")

    if args.output in ['json', 'both']:
        fetcher.save_to_json(f"{base_filename}.json")

    print("\n✅ 任务完成！")


if __name__ == "__main__":
    main()
