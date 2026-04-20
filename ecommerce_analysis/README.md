# 电商销售数据分析系统

一个完整的 Python 数据分析项目，用于分析电商平台销售数据，发现销售趋势、用户行为模式和产品表现。

## 项目结构

```
ecommerce_analysis/
├── __init__.py              # 包初始化
├── data_loader.py           # 数据加载模块
├── data_cleaner.py          # 数据清洗模块
├── analyzer.py              # 数据分析模块
├── visualizer.py            # 可视化模块
├── generate_data.py         # 模拟数据生成器
├── main.py                  # 主程序入口
├── requirements.txt         # 依赖包列表
├── README.md               # 项目说明
├── data/                   # 数据目录
│   └── ecommerce_sales_2023.csv
└── output/                 # 输出目录
    ├── *.png              # 可视化图表
    └── analysis_report.txt # 分析报告
```

## 技术栈

严格遵循原题要求：

- Python 3.8+
- Pandas: 数据处理和分析
- NumPy: 数值计算
- Matplotlib: 数据可视化

额外依赖（用于数据导出）：
- openpyxl: Excel文件支持

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 1. 快速开始

运行完整分析流程：

```bash
cd ecommerce_analysis
python main.py --generate
```

### 2. 使用已有数据

```bash
python main.py --data data/your_data.csv
```

### 3. 作为模块导入

```python
from main import EcommerceAnalytics

# 创建分析实例
analytics = EcommerceAnalytics()

# 运行完整分析
analytics.run_full_analysis(generate_new_data=True)
```

## 模块功能

### 数据加载模块 (data_loader.py)

- 支持多种数据格式读取（CSV、Excel、JSON）
- 数据源验证和错误处理
- 数据基本信息展示

```python
from data_loader import DataLoader

loader = DataLoader('data.csv')
data = loader.load()
loader.show_info()
```

### 数据清洗模块 (data_cleaner.py)

- 缺失值处理（删除、填充、插值）
- 重复值检测和处理
- 数据类型转换
- 异常值检测和处理（IQR、Z-score、MAD）
- 数据标准化和归一化（Min-Max、Z-score、Robust）

```python
from data_cleaner import DataCleaner

cleaner = DataCleaner(data)
cleaner.handle_missing(strategy='fill', method='mean')\
       .remove_duplicates()\
       .handle_outliers(columns=['price'], method='iqr')\
       .normalize(columns=['price'], method='minmax')

cleaned_data = cleaner.get_data()
```

### 数据分析模块 (analyzer.py)

- 描述性统计分析
- 分组聚合分析
- 时间序列分析
- 相关性分析
- 数据透视表
- RFM客户分析

```python
from analyzer import DataAnalyzer

analyzer = DataAnalyzer(data)

# 描述性统计
stats = analyzer.descriptive_stats()

# 分组分析
result = analyzer.group_by_analysis(
    group_cols='category',
    agg_cols=['sales'],
    agg_funcs=['sum', 'mean']
)

# 时间序列分析
ts = analyzer.time_series_analysis('date', 'sales', freq='M')

# RFM分析
rfm = analyzer.rfm_analysis('user_id', 'date', 'amount')
```

### 可视化模块 (visualizer.py)

- 基础图表：折线图、柱状图、饼图、散点图
- 高级图表：热力图、箱线图、小提琴图、直方图
- 多子图布局
- 图表美化
- 图表保存功能

```python
from visualizer import DataVisualizer

viz = DataVisualizer()

# 折线图
viz.line_chart(data, 'month', 'sales', title='月度销售趋势')

# 柱状图
viz.bar_chart(data, 'category', 'sales', title='类别销售')

# 热力图
viz.heatmap(correlation_matrix, title='相关性热力图')

# 保存图表
viz.line_chart(data, 'month', 'sales', save_path='trend.png')
```

## 数据说明

### 模拟数据字段

- `order_id`: 订单ID
- `user_id`: 用户ID
- `order_time`: 购买时间
- `category`: 产品类别（电子产品、服装鞋帽、食品饮料、家居用品、美妆护肤）
- `product_name`: 产品名称
- `unit_price`: 单价
- `quantity`: 购买数量
- `total_amount`: 订单金额
- `region`: 地区
- `city`: 城市
- `payment_method`: 支付方式
- `status`: 订单状态

### 数据特点

- 数据量：10,000 条订单记录
- 时间范围：2023年全年
- 包含约 5% 缺失值
- 包含约 2% 异常值
- 考虑季节性因素（618、双11等购物节）

## 输出结果

运行后会生成以下文件：

### 数据文件
- `data/ecommerce_sales_2023.csv` - CSV格式原始数据
- `data/ecommerce_sales_2023.xlsx` - Excel格式原始数据

### 可视化图表
- `monthly_sales_trend.png` - 月度销售趋势图
- `category_sales.png` - 类别销售额对比
- `category_pie.png` - 类别销售占比饼图
- `region_sales.png` - 地区销售对比
- `correlation_heatmap.png` - 相关性热力图
- `sales_boxplot.png` - 销售额箱线图
- `sales_distribution.png` - 销售额分布直方图
- `payment_distribution.png` - 支付方式分布
- `price_quantity_scatter.png` - 单价与数量散点图
- `dashboard.png` - 综合仪表板

### 分析报告
- `output/analysis_report.txt` - 文本格式分析报告

## 分析内容

1. **销售趋势分析**：月度销售变化趋势、同比增长
2. **产品分析**：各类别销售额、销量、占比
3. **地区分析**：各地区销售表现
4. **用户分析**：RFM客户分群、客户价值分析
5. **支付分析**：支付方式偏好
6. **时间分析**：购物时间分布、季节性因素

## 扩展功能

可以通过继承和扩展现有类来添加新功能：

```python
from analyzer import DataAnalyzer

class CustomAnalyzer(DataAnalyzer):
    def custom_analysis(self):
        # 添加自定义分析
        pass
```

## 许可证

MIT License
