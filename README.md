# 电商销售数据分析项目

一个完整的 Python 数据分析项目，用于分析电商平台一年的销售数据，挖掘销售趋势、用户行为模式和产品表现。

## 📋 项目概述

本项目实现了从数据生成、加载、清洗、分析到可视化的完整数据分析流程，采用模块化设计，便于扩展和维护。

### 主要功能
- 📊 **数据生成**：10,000条真实场景模拟数据（含缺失值和异常值）
- 📥 **数据加载**：支持 CSV、Excel、JSON 多种格式
- 🧹 **数据清洗**：缺失值、重复值、异常值处理，类型转换
- 🔍 **数据分析**：描述统计、分组聚合、时间序列、相关性、透视表
- 👤 **用户行为分析**：复购率、价值分层、购买偏好
- 📈 **可视化**：折线图、柱状图、饼图、热力图、箱线图等

## 🛠️ 技术栈

- Python 3.8+
- Pandas - 数据处理
- NumPy - 数值计算
- Matplotlib - 数据可视化
- OpenPyXL - Excel文件支持

## 📁 项目结构

```
ecommerce_analysis/
├── src/                          # 核心模块
│   ├── __init__.py               # 模块导出
│   ├── data_loader.py            # 数据加载模块
│   ├── data_cleaner.py           # 数据清洗模块
│   ├── analyzer.py               # 数据分析模块
│   └── visualizer.py             # 可视化模块
├── data/                         # 数据目录
│   ├── ecommerce_sales_2023.csv  # 原始数据 (CSV)
│   ├── ecommerce_sales_2023.xlsx # 原始数据 (Excel)
│   ├── ecommerce_sales_2023.json # 原始数据 (JSON)
│   └── cleaned_sales_data.csv    # 清洗后的数据
├── output/                       # 图表输出目录
│   ├── sales_trend_monthly.png   # 销售趋势图
│   ├── category_sales_bar.png    # 品类销售柱状图
│   ├── region_sales_pie.png      # 地区占比饼图
│   ├── correlation_heatmap.png   # 相关性热力图
│   ├── sales_boxplot.png         # 分布箱线图
│   └── monthly_trend_line.png    # 月度趋势线图
├── main.py                       # 主程序入口
├── generate_data.py              # 模拟数据生成脚本
└── requirements.txt              # 依赖清单
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行完整分析

```bash
python main.py
```

这将自动执行完整流程：
- 生成 10,000 条模拟销售数据
- 加载并验证数据
- 执行完整的数据清洗流程
- 进行多维度数据分析（含用户行为分析）
- 生成 6 种可视化图表

### 3. 单独使用模块

```python
from src import DataLoader, DataCleaner, SalesAnalyzer, SalesVisualizer

# 1. 加载数据
loader = DataLoader()
df = loader.load_data('data/ecommerce_sales_2023.csv')
loader.show_basic_info()

# 2. 数据清洗
cleaner = DataCleaner(df)
cleaner.remove_duplicates()
cleaner.handle_missing_values(strategy='auto')
cleaner.handle_outliers(['销售金额'], method='cap')
cleaned_df = cleaner.get_cleaned_data()

# 3. 数据分析
analyzer = SalesAnalyzer(cleaned_df)
analyzer.print_summary_report()

# 4. 用户行为分析
behavior = analyzer.user_behavior_analysis('用户ID', '购买时间', '销售金额')
analyzer.print_user_behavior_report(behavior)

# 5. 数据可视化
visualizer = SalesVisualizer(cleaned_df, output_dir='output')
visualizer.sales_trend('购买时间', '销售金额', filename='trend.png')
```

## 📦 模块说明

### 1. 数据加载模块 (data_loader.py)

**核心功能：**
- 支持 CSV、Excel、JSON 格式读取
- 文件存在性验证和错误处理
- 数据源完整性验证（必填列检查）
- 数据基本信息展示
- 缺失值统计和重复值检测

**主要方法：**
```python
load_data(file_path)          # 加载数据
validate_data(required_cols)  # 验证数据源
show_basic_info()             # 显示数据概况
show_sample(n=5)              # 显示数据样本
```

### 2. 数据清洗模块 (data_cleaner.py)

**核心功能：**
- **缺失值处理**：自动策略、删除、均值、中位数、众数、插值
- **重复值处理**：检测并删除重复记录
- **类型转换**：日期、数值类型智能转换
- **异常值处理**：IQR/Z-score检测，支持删除/盖帽/中位数替换
- **数据标准化**：Z-score标准化和Min-Max归一化

**主要方法：**
```python
handle_missing_values(strategy)  # 缺失值处理
remove_duplicates()              # 去重
convert_data_types(mapping)      # 类型转换
handle_outliers(columns)         # 异常值处理
standardize(columns)             # 标准化
normalize(columns)               # 归一化
```

### 3. 数据分析模块 (analyzer.py)

**核心功能：**
- **描述性统计**：计数、均值、标准差、变异系数
- **分组聚合**：多维度分组统计分析
- **时间序列**：日/周/月/季度趋势，增长率计算
- **相关性分析**：Pearson相关系数矩阵
- **数据透视表**：多维交叉分析
- **品类分析**：各产品类别销售表现
- **地区分析**：各区域销售对比
- **用户行为分析**：复购率、价值分层、购买偏好

**主要方法：**
```python
descriptive_stats()              # 描述性统计
group_analysis(group_cols)       # 分组聚合
time_series_analysis()           # 时间序列
correlation_analysis()           # 相关性
create_pivot_table()             # 透视表
category_performance()           # 品类分析
region_analysis()                # 地区分析
user_behavior_analysis()         # 用户行为模式
```

### 4. 可视化模块 (visualizer.py)

**支持的图表类型：**
- 📈 **折线图**：时间趋势展示
- 📊 **柱状图**：分类对比（横向/纵向）
- 🥧 **饼图**：占比分析
- ⚬ **散点图**：相关性可视化
- 🔥 **热力图**：相关矩阵可视化
- 📦 **箱线图**：数据分布与异常值
- 🎻 **小提琴图**：分布密度展示
- 🧩 **多子图**：自定义网格布局

**主要方法：**
```python
line_chart()            # 折线图
bar_chart()             # 柱状图
pie_chart()             # 饼图
scatter_plot()          # 散点图
heatmap()               # 热力图
box_plot()              # 箱线图
violin_plot()           # 小提琴图
multi_subplot()         # 多子图
sales_trend()           # 销售趋势专用
```

## 📊 输出说明

### 数据输出

**原始数据字段（9列）：**
| 字段 | 说明 | 示例 |
|------|------|------|
| 订单ID | 唯一订单编号 | ORD100001 |
| 用户ID | 用户标识 | USER1234 |
| 产品类别 | 8个品类 | 电子产品/服装鞋帽 |
| 销售金额 | 订单金额（元） | 156.80 |
| 购买数量 | 购买商品数量 | 1-5 |
| 购买时间 | 下单时间 | 2023-01-15 14:30:00 |
| 地区 | 7个大区 | 华东/华南/华北 |
| 用户年龄 | 用户年龄 | 18-64 |
| 用户性别 | 用户性别 | 男/女 |

**数据质量说明：**
- 缺失值：约 5%（真实场景模拟）
- 重复值：约 1%
- 异常值：约 2%（销售金额异常）

### 分析输出

运行完成后将生成以下分析结果：

1. **总体概览**
   - 总销售额、总订单数、平均客单价
   - 产品类别数、客户总数、覆盖地区数

2. **品类分析**
   - 各品类销售额、订单量、平均单价、市场占比

3. **地区分析**
   - 各地区销售额、订单量、平均客单价、销售占比

4. **时间序列分析**
   - 月度销售趋势、环比增长率

5. **用户行为模式分析**
   - 用户总数、复购率、人均购买次数
   - 用户价值分层（高/中/低）
   - 购买频次分布
   - 购买时间段偏好
   - 购买星期分布

### 可视化输出

| 文件名 | 图表类型 | 说明 |
|--------|----------|------|
| sales_trend_monthly.png | 折线图 | 月度销售趋势（带数据标签） |
| category_sales_bar.png | 柱状图 | 各品类销售总额对比 |
| region_sales_pie.png | 饼图 | 各地区销售额占比 |
| correlation_heatmap.png | 热力图 | 数值变量相关性 |
| sales_boxplot.png | 箱线图 | 销售金额与购买数量分布 |
| monthly_trend_line.png | 折线图 | 月度趋势详情 |

## 💡 示例输出预览

```
======================================================================
📊 电商销售数据分析报告
======================================================================

总体概览:
  - 总销售额: ¥1,164,531.27
  - 总订单数: 10,000
  - 平均客单价: ¥116.45

👤 用户行为模式分析:
  - 用户总数: 3,645 人
  - 复购率: 35.8%
  - 人均购买次数: 2.7 次
  - 高价值用户: 452 人
  - 最活跃时段: 下午(13-18点)
  - 最活跃日期: 周五
```

## 📝 自定义配置

### 修改数据参数

编辑 `generate_data.py`：
```python
# 调整数据量
generate_ecommerce_data(num_records=50000)

# 修改产品类别
product_categories = ['品类A', '品类B', ...]

# 调整缺失值比例
missing_mask = np.random.choice([True, False], p=[0.10, 0.90])
```

### 自定义图表样式

编辑 `src/visualizer.py`：
```python
# 修改颜色主题
self.colors = ['#color1', '#color2', ...]

# 修改默认图片尺寸
figsize = (16, 9)
```

## 🔧 常见问题

**Q: 中文显示乱码怎么办？**
- 系统已自动配置 SimHei、PingFang SC 等中文字体
- Linux 系统可安装文泉驿微米黑：`sudo apt-get install fonts-wqy-microhei`

**Q: 如何加载自己的数据？**
```python
loader = DataLoader()
df = loader.load_data('your_data.csv')
```

**Q: 如何添加新的分析指标？**
- 在 `src/analyzer.py` 中添加新的分析方法即可

## 📄 许可证

MIT License
