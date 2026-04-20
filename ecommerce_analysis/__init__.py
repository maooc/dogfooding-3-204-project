"""
电商销售数据分析系统

一个完整的 Python 数据分析项目，用于分析电商平台销售数据。

模块说明:
- data_loader: 数据加载模块，支持 CSV、Excel、JSON 格式
- data_cleaner: 数据清洗模块，处理缺失值、异常值等
- analyzer: 数据分析模块，提供统计分析功能
- visualizer: 可视化模块，生成各类图表
- generate_data: 模拟数据生成器
- main: 主程序入口

使用示例:
    from main import EcommerceAnalytics
    
    # 创建分析实例
    analytics = EcommerceAnalytics()
    
    # 运行完整分析
    analytics.run_full_analysis(generate_new_data=True)
"""

__version__ = "1.0.0"
__author__ = "Data Analyst"

from .data_loader import DataLoader, load_data
from .data_cleaner import DataCleaner
from .analyzer import DataAnalyzer
from .visualizer import DataVisualizer
from .generate_data import EcommerceDataGenerator
from .main import EcommerceAnalytics

__all__ = [
    'DataLoader',
    'load_data',
    'DataCleaner',
    'DataAnalyzer',
    'DataVisualizer',
    'EcommerceDataGenerator',
    'EcommerceAnalytics'
]
