#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
评论数据分析脚本
分析爬取到的评论数据，提取痛点和关键词
"""

import pandas as pd
import json
from collections import Counter
import re
import argparse
from typing import List, Dict


class ReviewAnalyzer:
    """评论分析器"""

    def __init__(self, file_path: str):
        """
        初始化
        :param file_path: 评论数据文件路径（支持.xlsx或.json）
        """
        self.file_path = file_path
        self.df = None
        self.load_data()

    def load_data(self):
        """加载数据"""
        if self.file_path.endswith('.xlsx'):
            self.df = pd.read_excel(self.file_path)
        elif self.file_path.endswith('.json'):
            with open(self.file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.df = pd.DataFrame(data)
        else:
            raise ValueError("不支持的文件格式，请使用.xlsx或.json")

        print(f"✅ 数据加载成功，共 {len(self.df)} 条评论")

    def analyze_ratings(self):
        """评分分析"""
        print("\n" + "="*60)
        print("📊 评分分析")
        print("="*60)

        rating_stats = self.df['rating'].value_counts().sort_index(ascending=False)
        total = len(self.df)

        for rating, count in rating_stats.items():
            percentage = (count / total) * 100
            bar = "█" * int(percentage / 2)
            print(f"{rating}星: {bar} {count:4d} ({percentage:5.1f}%)")

        print(f"\n平均评分: {self.df['rating'].mean():.2f}")
        print(f"好评率（4-5星）: {((rating_stats.get(4, 0) + rating_stats.get(5, 0)) / total * 100):.1f}%")
        print(f"差评率（1-2星）: {((rating_stats.get(1, 0) + rating_stats.get(2, 0)) / total * 100):.1f}%")

    def analyze_keywords(self, min_rating: int = None, max_rating: int = None, top_n: int = 20):
        """
        关键词分析
        :param min_rating: 最小评分（用于筛选差评）
        :param max_rating: 最大评分
        :param top_n: 显示前N个关键词
        """
        # 筛选评论
        df_filtered = self.df.copy()
        if min_rating is not None:
            df_filtered = df_filtered[df_filtered['rating'] >= min_rating]
        if max_rating is not None:
            df_filtered = df_filtered[df_filtered['rating'] <= max_rating]

        rating_desc = ""
        if min_rating and max_rating:
            rating_desc = f"（{min_rating}-{max_rating}星）"
        elif min_rating:
            rating_desc = f"（≥{min_rating}星）"
        elif max_rating:
            rating_desc = f"（≤{max_rating}星）"

        print(f"\n" + "="*60)
        print(f"🔑 关键词分析{rating_desc}")
        print("="*60)
        print(f"分析样本: {len(df_filtered)} 条评论")

        # 合并标题和内容
        all_text = ' '.join(df_filtered['title'].fillna('') + ' ' + df_filtered['content'].fillna(''))

        # 提取关键词（中文词汇）
        keywords = re.findall(r'[\u4e00-\u9fa5]{2,}', all_text)
        keyword_counts = Counter(keywords)

        print(f"\nTOP {top_n} 高频词:")
        for i, (keyword, count) in enumerate(keyword_counts.most_common(top_n), 1):
            print(f"  {i:2d}. {keyword:10s} - {count:4d} 次")

    def analyze_negative_reviews(self, max_rating: int = 2, top_n: int = 10):
        """
        分析差评
        :param max_rating: 差评定义（≤该分数）
        :param top_n: 显示前N条差评
        """
        print(f"\n" + "="*60)
        print(f"⚠️ 差评分析（≤{max_rating}星）")
        print("="*60)

        negative_reviews = self.df[self.df['rating'] <= max_rating].copy()
        print(f"差评数量: {len(negative_reviews)} ({len(negative_reviews)/len(self.df)*100:.1f}%)")

        if negative_reviews.empty:
            print("没有差评")
            return

        print(f"\n📝 典型差评示例（前{top_n}条）:")
        for i, (idx, review) in enumerate(negative_reviews.head(top_n).iterrows(), 1):
            print(f"\n{i}. [{review['rating']}星] {review['title']}")
            print(f"   {review['content'][:150]}...")
            print(f"   版本: {review['version']} | 日期: {review['date'][:10]}")

    def extract_pain_points(self, max_rating: int = 2):
        """
        提取痛点关键词
        :param max_rating: 差评定义
        """
        print(f"\n" + "="*60)
        print(f"🎯 痛点提取（≤{max_rating}星差评）")
        print("="*60)

        negative_reviews = self.df[self.df['rating'] <= max_rating]
        all_text = ' '.join(negative_reviews['title'].fillna('') + ' ' + negative_reviews['content'].fillna(''))

        # 常见痛点关键词
        pain_point_keywords = [
            '收费', '付费', '圈钱', '上限', '限制',
            '丢失', '清空', '重置', '恢复',
            '卡顿', '崩溃', '闪退', 'bug', 'BUG',
            '广告', '烦人',
            '没用', '没有用', '效果差', '不好用',
            '太难', '太简单', '不合适',
            '不能', '无法', '不支持'
        ]

        found_pain_points = {}
        for keyword in pain_point_keywords:
            count = all_text.count(keyword)
            if count > 0:
                found_pain_points[keyword] = count

        # 按频率排序
        sorted_pain_points = sorted(found_pain_points.items(), key=lambda x: x[1], reverse=True)

        print(f"\n检测到的痛点关键词:")
        for keyword, count in sorted_pain_points[:15]:
            print(f"  • {keyword:10s}: {count:3d} 次")

    def compare_versions(self):
        """版本对比分析"""
        print(f"\n" + "="*60)
        print(f"📱 版本对比分析")
        print("="*60)

        # 按版本分组统计评分
        version_stats = self.df.groupby('version')['rating'].agg(['mean', 'count']).sort_values('count', ascending=False)

        print("\nTOP 10 版本评分:")
        print(f"{'版本':<15s} {'平均评分':>10s} {'评论数':>10s}")
        print("-" * 40)
        for version, stats in version_stats.head(10).iterrows():
            print(f"{version:<15s} {stats['mean']:>10.2f} {int(stats['count']):>10d}")

    def generate_report(self, output_file: str = "analysis_report.txt"):
        """
        生成完整分析报告
        :param output_file: 输出文件名
        """
        import sys
        from io import StringIO

        # 重定向输出到字符串
        old_stdout = sys.stdout
        sys.stdout = StringIO()

        # 运行所有分析
        self.analyze_ratings()
        self.analyze_keywords()
        self.analyze_keywords(max_rating=2, top_n=15)  # 差评关键词
        self.analyze_keywords(min_rating=4, top_n=15)  # 好评关键词
        self.analyze_negative_reviews(max_rating=2, top_n=10)
        self.extract_pain_points(max_rating=2)
        self.compare_versions()

        # 获取输出内容
        output = sys.stdout.getvalue()
        sys.stdout = old_stdout

        # 保存到文件
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(output)

        # 打印到控制台
        print(output)
        print(f"\n✅ 分析报告已保存: {output_file}")


def main():
    parser = argparse.ArgumentParser(description='评论数据分析工具')
    parser.add_argument('file', type=str, help='评论数据文件路径（.xlsx或.json）')
    parser.add_argument('--report', action='store_true', help='生成完整分析报告')
    parser.add_argument('--output', type=str, default='analysis_report.txt', help='报告输出文件名')

    args = parser.parse_args()

    print(f"📂 加载文件: {args.file}")
    analyzer = ReviewAnalyzer(args.file)

    if args.report:
        analyzer.generate_report(args.output)
    else:
        # 交互式分析
        analyzer.analyze_ratings()
        analyzer.analyze_keywords()
        analyzer.analyze_keywords(max_rating=2, top_n=15)
        analyzer.extract_pain_points(max_rating=2)
        analyzer.analyze_negative_reviews(max_rating=2, top_n=5)


if __name__ == "__main__":
    main()
