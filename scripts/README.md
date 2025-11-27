# APP评论爬取与分析工具

## 功能介绍

本工具包含两个脚本：
1. **fetch_appstore_reviews.py** - 爬取App Store评论数据
2. **analyze_reviews.py** - 分析评论数据，提取痛点和关键词

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 1. 爬取评论数据

#### 基础用法（爬取墨墨背单词）
```bash
python fetch_appstore_reviews.py
```

#### 爬取其他预设APP
```bash
# 不背单词
python fetch_appstore_reviews.py --app bbdc

# 百词斩
python fetch_appstore_reviews.py --app baicizhan

# 扇贝单词
python fetch_appstore_reviews.py --app shanbay

# 有道词典
python fetch_appstore_reviews.py --app youdao
```

#### 自定义APP ID
```bash
python fetch_appstore_reviews.py --app custom --app-id 1234567890
```

#### 高级选项
```bash
# 爬取20页（约1000条评论）
python fetch_appstore_reviews.py --app momo --pages 20

# 只导出JSON格式
python fetch_appstore_reviews.py --app momo --output json

# 只导出Excel格式
python fetch_appstore_reviews.py --app momo --output excel

# 爬取美国区App Store
python fetch_appstore_reviews.py --app momo --country us
```

### 2. 分析评论数据

#### 基础分析
```bash
python analyze_reviews.py reviews_momo_20251124_143022.xlsx
```

#### 生成完整分析报告
```bash
python analyze_reviews.py reviews_momo_20251124_143022.xlsx --report
```

#### 自定义报告文件名
```bash
python analyze_reviews.py reviews_momo_20251124_143022.xlsx --report --output 墨墨背单词分析报告.txt
```

## 输出文件说明

### 爬取输出
- `reviews_[app]_[timestamp].xlsx` - Excel格式评论数据
- `reviews_[app]_[timestamp].json` - JSON格式评论数据

### 分析输出
- `analysis_report.txt` - 完整分析报告

## 分析报告内容

分析报告包含以下内容：

1. **评分分析**
   - 评分分布
   - 平均评分
   - 好评率/差评率

2. **关键词分析**
   - 全部评论高频词
   - 差评高频词（1-2星）
   - 好评高频词（4-5星）

3. **痛点提取**
   - 自动识别常见痛点关键词
   - 按频率排序

4. **典型差评示例**
   - 显示前10条低分评论
   - 包含标题、内容、版本、日期

5. **版本对比**
   - 不同版本的评分对比
   - 识别版本更新后的评价变化

## 预设APP列表

| 代码 | APP名称 | APP ID |
|------|---------|--------|
| momo | 墨墨背单词 | 1292809498 |
| bbdc | 不背单词 | 698570469 |
| baicizhan | 百词斩 | 531575746 |
| shanbay | 扇贝单词 | 527277681 |
| youdao | 有道词典 | 491854842 |

## 如何找到APP ID

1. 在App Store搜索APP
2. 打开APP页面
3. 查看URL，如：`https://apps.apple.com/cn/app/id1292809498`
4. `1292809498` 就是APP ID

## 常见问题

### Q: 爬取速度慢？
A: 脚本已内置1秒延迟避免被限流，这是正常现象。如需加快可修改 `time.sleep(1)` 但可能被封IP。

### Q: 只能爬取500条评论？
A: App Store API限制每次最多返回50条，10页共500条。如需更多可以：
1. 增加 `--pages` 参数（但可能遇到重复数据）
2. 过一段时间再爬（会有新评论）

### Q: 如何爬取安卓应用市场评论？
A: 本脚本仅支持App Store。爬取华为、小米等安卓市场需要不同的脚本，可使用：
- https://github.com/wxxlamp/AppSpider

### Q: 数据分析结果不准确？
A: 关键词分析基于简单的词频统计，对于复杂语义理解有限。建议结合人工阅读典型评论。

## 数据使用注意事项

1. **合法性**：仅用于学习和市场调研，不用于商业用途
2. **隐私**：评论数据包含用户昵称，请妥善保管
3. **时效性**：评论数据会随时间变化，建议定期更新

## 后续优化方向

1. 添加情感分析（正面/负面情绪识别）
2. 添加中文分词和更准确的关键词提取
3. 支持多个APP对比分析
4. 添加可视化图表（词云、趋势图等）
5. 支持定时自动爬取和监控

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！
