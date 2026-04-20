"""
电商销售数据分析系统 - 主程序入口
整合数据加载、清洗、分析和可视化模块，完成完整的分析流程
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
import logging
from datetime import datetime

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 导入各模块
from data_loader import DataLoader
from data_cleaner import DataCleaner
from analyzer import DataAnalyzer
from visualizer import DataVisualizer
from generate_data import EcommerceDataGenerator


class EcommerceAnalytics:
    """电商数据分析主类"""
    
    def __init__(self, data_path: str = None):
        """
        初始化分析系统
        
        Args:
            data_path: 数据文件路径，如果为None则生成模拟数据
        """
        self.data_path = data_path
        self.raw_data: pd.DataFrame = None
        self.cleaned_data: pd.DataFrame = None
        self.loader: DataLoader = None
        self.cleaner: DataCleaner = None
        self.analyzer: DataAnalyzer = None
        self.visualizer: DataVisualizer = None
        
    def load_or_generate_data(self, generate_new: bool = False) -> pd.DataFrame:
        """
        加载或生成数据
        
        Args:
            generate_new: 是否强制生成新数据
            
        Returns:
            pd.DataFrame: 原始数据
        """
        print("\n" + "=" * 60)
        print("步骤 1: 数据加载/生成")
        print("=" * 60)
        
        if generate_new or self.data_path is None:
            logger.info("生成模拟电商销售数据...")
            generator = EcommerceDataGenerator(
                n_records=10000,
                missing_rate=0.05,
                outlier_rate=0.02,
                random_seed=42
            )
            self.raw_data = generator.generate()
            generator.save()
            self.data_path = "data/ecommerce_sales_2023.csv"
        else:
            logger.info(f"从文件加载数据: {self.data_path}")
            self.loader = DataLoader(self.data_path)
            self.raw_data = self.loader.load()
        
        logger.info(f"数据加载完成: {len(self.raw_data)} 行 × {len(self.raw_data.columns)} 列")
        return self.raw_data
    
    def explore_data(self) -> None:
        """探索数据基本信息"""
        print("\n" + "=" * 60)
        print("步骤 2: 数据探索")
        print("=" * 60)
        
        if self.loader:
            self.loader.show_info()
        else:
            print(f"\n数据形状: {self.raw_data.shape}")
            print(f"\n列名: {list(self.raw_data.columns)}")
            print(f"\n数据类型:\n{self.raw_data.dtypes}")
            print(f"\n缺失值统计:\n{self.raw_data.isnull().sum()}")
            print(f"\n描述性统计:\n{self.raw_data.describe()}")
    
    def clean_data(self) -> pd.DataFrame:
        """
        清洗数据
        
        Returns:
            pd.DataFrame: 清洗后的数据
        """
        print("\n" + "=" * 60)
        print("步骤 3: 数据清洗")
        print("=" * 60)
        
        self.cleaner = DataCleaner(self.raw_data)
        
        # 1. 处理缺失值
        logger.info("处理缺失值...")
        self.cleaner.handle_missing(
            strategy='fill',
            columns=['unit_price', 'quantity'],
            method='median'
        )
        self.cleaner.handle_missing(
            strategy='fill',
            columns=['category', 'payment_method', 'status'],
            method='mode'
        )
        
        # 2. 删除重复值
        logger.info("处理重复值...")
        self.cleaner.remove_duplicates(subset=['order_id'])
        
        # 3. 处理异常值
        logger.info("处理异常值...")
        self.cleaner.handle_outliers(
            columns=['unit_price', 'total_amount'],
            method='iqr',
            action='clip'
        )
        
        # 4. 数据类型转换
        logger.info("转换数据类型...")
        self.cleaner.convert_types({
            'order_time': 'datetime64'
        })
        
        # 5. 重新计算total_amount
        logger.info("重新计算订单金额...")
        self.cleaner.data['total_amount'] = (
            self.cleaner.data['unit_price'] * self.cleaner.data['quantity']
        )
        
        self.cleaned_data = self.cleaner.get_data()
        
        logger.info("数据清洗完成！")
        logger.info(f"清洗后数据: {len(self.cleaned_data)} 行")
        
        # 输出清洗日志
        cleaning_report = self.cleaner.get_cleaning_report()
        if not cleaning_report.empty:
            print("\n清洗操作记录:")
            print(cleaning_report.to_string())
        
        return self.cleaned_data
    
    def analyze_data(self) -> dict:
        """
        数据分析
        
        Returns:
            dict: 分析结果
        """
        print("\n" + "=" * 60)
        print("步骤 4: 数据分析")
        print("=" * 60)
        
        self.analyzer = DataAnalyzer(self.cleaned_data)
        results = {}
        
        # 1. 描述性统计
        logger.info("计算描述性统计...")
        desc_stats = self.analyzer.descriptive_stats(
            columns=['unit_price', 'quantity', 'total_amount']
        )
        print("\n描述性统计:")
        print(desc_stats)
        results['descriptive_stats'] = desc_stats
        
        # 2. 类别统计
        logger.info("计算类别统计...")
        cat_summary = self.analyzer.categorical_summary(
            columns=['category', 'region', 'payment_method', 'status']
        )
        print("\n产品类别分布:")
        print(cat_summary.get('category', pd.DataFrame()))
        results['categorical_summary'] = cat_summary
        
        # 3. 按类别分组分析
        logger.info("按类别分组分析...")
        category_analysis = self.analyzer.group_by_analysis(
            group_cols='category',
            agg_cols=['total_amount', 'quantity'],
            agg_funcs=['sum', 'mean', 'count'],
            sort_by='total_amount_sum',
            ascending=False
        )
        print("\n各类别销售分析:")
        print(category_analysis)
        results['category_analysis'] = category_analysis
        
        # 4. 按地区分组分析
        logger.info("按地区分组分析...")
        region_analysis = self.analyzer.group_by_analysis(
            group_cols='region',
            agg_cols=['total_amount', 'quantity'],
            agg_funcs=['sum', 'mean'],
            sort_by='total_amount_sum',
            ascending=False
        )
        print("\n各地区销售分析:")
        print(region_analysis)
        results['region_analysis'] = region_analysis
        
        # 5. 时间序列分析
        logger.info("时间序列分析...")
        time_series = self.analyzer.time_series_analysis(
            date_col='order_time',
            value_col='total_amount',
            freq='M',
            agg_func='sum'
        )
        print("\n月度销售趋势:")
        print(time_series)
        results['time_series'] = time_series
        
        # 6. 相关性分析
        logger.info("相关性分析...")
        correlation = self.analyzer.correlation_analysis(
            columns=['unit_price', 'quantity', 'total_amount']
        )
        print("\n相关性矩阵:")
        print(correlation)
        results['correlation'] = correlation
        
        # 7. 透视表分析
        logger.info("透视表分析...")
        pivot = self.analyzer.create_pivot_table(
            index='region',
            columns='category',
            values='total_amount',
            aggfunc='sum',
            fill_value=0
        )
        print("\n地区×类别透视表:")
        print(pivot)
        results['pivot_table'] = pivot
        
        # 8. RFM分析
        logger.info("RFM客户分析...")
        try:
            rfm = self.analyzer.rfm_analysis(
                customer_col='user_id',
                date_col='order_time',
                amount_col='total_amount'
            )
            print("\nRFM分析结果（前10名客户）:")
            print(rfm.head(10))
            results['rfm'] = rfm
        except Exception as e:
            logger.warning(f"RFM分析失败: {str(e)}")
        
        return results
    
    def visualize_data(self) -> None:
        """数据可视化"""
        print("\n" + "=" * 60)
        print("步骤 5: 数据可视化")
        print("=" * 60)
        
        self.visualizer = DataVisualizer(figsize=(12, 8), dpi=100)
        
        # 1. 月度销售趋势（折线图）
        logger.info("生成月度销售趋势图...")
        monthly_sales = self.cleaned_data.groupby(
            pd.Grouper(key='order_time', freq='M')
        )['total_amount'].sum().reset_index()
        monthly_sales['月份'] = monthly_sales['order_time'].dt.strftime('%Y-%m')
        
        self.visualizer.line_chart(
            monthly_sales,
            x_col='月份',
            y_col='total_amount',
            title='2023年月度销售趋势',
            xlabel='月份',
            ylabel='销售金额（元）',
            save_path='monthly_sales_trend.png'
        )
        
        # 2. 产品类别销售（柱状图）
        logger.info("生成产品类别销售图...")
        category_sales = self.cleaned_data.groupby('category')['total_amount'].sum().reset_index()
        category_sales = category_sales.sort_values('total_amount', ascending=True)
        
        self.visualizer.bar_chart(
            category_sales,
            x_col='category',
            y_col='total_amount',
            title='各类别销售额对比',
            xlabel='产品类别',
            ylabel='销售金额（元）',
            save_path='category_sales.png'
        )
        
        # 3. 产品类别占比（饼图）
        logger.info("生成产品类别占比图...")
        self.visualizer.pie_chart(
            category_sales.sort_values('total_amount', ascending=False),
            label_col='category',
            value_col='total_amount',
            title='产品类别销售占比',
            save_path='category_pie.png'
        )
        
        # 4. 地区销售对比（柱状图）
        logger.info("生成地区销售对比图...")
        region_sales = self.cleaned_data.groupby('region')['total_amount'].sum().reset_index()
        region_sales = region_sales.sort_values('total_amount', ascending=False)
        
        self.visualizer.bar_chart(
            region_sales,
            x_col='region',
            y_col='total_amount',
            title='各地区销售额对比',
            xlabel='地区',
            ylabel='销售金额（元）',
            save_path='region_sales.png'
        )
        
        # 5. 相关性热力图
        logger.info("生成相关性热力图...")
        corr_data = self.cleaned_data[['unit_price', 'quantity', 'total_amount']].corr()
        self.visualizer.heatmap(
            corr_data,
            title='数值变量相关性热力图',
            annot=True,
            save_path='correlation_heatmap.png'
        )
        
        # 6. 销售额分布（箱线图）
        logger.info("生成销售额箱线图...")
        self.visualizer.box_plot(
            self.cleaned_data,
            x_col='category',
            y_col='total_amount',
            title='各类别销售额分布（箱线图）',
            save_path='sales_boxplot.png'
        )
        
        # 7. 销售额分布（直方图）
        logger.info("生成销售额分布直方图...")
        self.visualizer.histogram(
            self.cleaned_data,
            col='total_amount',
            title='订单金额分布',
            xlabel='订单金额（元）',
            save_path='sales_distribution.png'
        )
        
        # 8. 支付方式分布（饼图）
        logger.info("生成支付方式分布图...")
        payment_dist = self.cleaned_data['payment_method'].value_counts().reset_index()
        payment_dist.columns = ['payment_method', 'count']
        
        self.visualizer.pie_chart(
            payment_dist,
            label_col='payment_method',
            value_col='count',
            title='支付方式分布',
            save_path='payment_distribution.png'
        )
        
        # 9. 散点图：单价 vs 数量
        logger.info("生成散点图...")
        sample_data = self.cleaned_data.sample(n=min(1000, len(self.cleaned_data)))
        self.visualizer.scatter_plot(
            sample_data,
            x_col='unit_price',
            y_col='quantity',
            color_col='category',
            title='单价与数量关系散点图',
            xlabel='单价（元）',
            ylabel='数量',
            save_path='price_quantity_scatter.png'
        )
        
        # 10. 综合仪表板
        logger.info("生成综合仪表板...")
        dashboard_data = self.cleaned_data.groupby('category').agg({
            'total_amount': 'sum',
            'quantity': 'sum',
            'order_id': 'count'
        }).reset_index()
        dashboard_data.columns = ['category', 'total_sales', 'total_qty', 'order_count']
        
        charts_config = [
            {'type': 'bar', 'x': 'category', 'y': 'total_sales', 'title': '类别销售额'},
            {'type': 'bar', 'x': 'category', 'y': 'order_count', 'title': '订单数量'},
            {'type': 'pie', 'x': 'category', 'y': 'total_qty', 'title': '销量占比'},
            {'type': 'bar', 'x': 'category', 'y': 'total_qty', 'title': '总销量'}
        ]
        
        self.visualizer.create_dashboard(
            dashboard_data,
            charts_config,
            title='电商销售数据综合看板',
            save_path='dashboard.png'
        )
        
        logger.info("所有图表已生成并保存到 output 目录")
    
    def generate_report(self) -> str:
        """
        生成分析报告
        
        Returns:
            str: 报告内容
        """
        print("\n" + "=" * 60)
        print("步骤 6: 生成分析报告")
        print("=" * 60)
        
        report = []
        report.append("=" * 80)
        report.append("电商销售数据分析报告")
        report.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("=" * 80)
        
        # 数据概览
        report.append("\n【数据概览】")
        report.append(f"原始数据记录数: {len(self.raw_data)}")
        report.append(f"清洗后记录数: {len(self.cleaned_data)}")
        report.append(f"数据时间范围: {self.cleaned_data['order_time'].min()} 至 {self.cleaned_data['order_time'].max()}")
        report.append(f"总用户数: {self.cleaned_data['user_id'].nunique()}")
        
        # 销售概况
        report.append("\n【销售概况】")
        total_sales = self.cleaned_data['total_amount'].sum()
        total_orders = len(self.cleaned_data)
        avg_order_value = self.cleaned_data['total_amount'].mean()
        
        report.append(f"总销售额: ¥{total_sales:,.2f}")
        report.append(f"总订单数: {total_orders:,}")
        report.append(f"平均订单金额: ¥{avg_order_value:.2f}")
        report.append(f"总销量: {self.cleaned_data['quantity'].sum():,} 件")
        
        # 品类分析
        report.append("\n【品类分析】")
        category_sales = self.cleaned_data.groupby('category')['total_amount'].sum().sort_values(ascending=False)
        for cat, sales in category_sales.items():
            pct = sales / total_sales * 100
            report.append(f"  {cat}: ¥{sales:,.2f} ({pct:.1f}%)")
        
        # 地区分析
        report.append("\n【地区分析】")
        region_sales = self.cleaned_data.groupby('region')['total_amount'].sum().sort_values(ascending=False)
        for region, sales in region_sales.items():
            pct = sales / total_sales * 100
            report.append(f"  {region}: ¥{sales:,.2f} ({pct:.1f}%)")
        
        # 支付方式
        report.append("\n【支付方式】")
        payment_dist = self.cleaned_data['payment_method'].value_counts(normalize=True) * 100
        for method, pct in payment_dist.items():
            report.append(f"  {method}: {pct:.1f}%")
        
        # 订单状态
        report.append("\n【订单状态】")
        status_dist = self.cleaned_data['status'].value_counts(normalize=True) * 100
        for status, pct in status_dist.items():
            report.append(f"  {status}: {pct:.1f}%")
        
        # 主要发现
        report.append("\n【主要发现】")
        report.append(f"1. 销售冠军品类: {category_sales.index[0]} (¥{category_sales.iloc[0]:,.2f})")
        report.append(f"2. 最佳销售地区: {region_sales.index[0]} (¥{region_sales.iloc[0]:,.2f})")
        report.append(f"3. 最受欢迎的支付方式: {payment_dist.index[0]} ({payment_dist.iloc[0]:.1f}%)")
        
        # 保存报告
        report_text = "\n".join(report)
        
        output_path = Path('output')
        output_path.mkdir(exist_ok=True)
        report_file = output_path / 'analysis_report.txt'
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report_text)
        
        logger.info(f"分析报告已保存: {report_file}")
        
        return report_text
    
    def run_full_analysis(self, generate_new_data: bool = False) -> None:
        """
        运行完整分析流程
        
        Args:
            generate_new_data: 是否生成新数据
        """
        print("\n" + "=" * 80)
        print(" " * 20 + "电商销售数据分析系统")
        print("=" * 80)
        
        try:
            # 1. 加载/生成数据
            self.load_or_generate_data(generate_new=generate_new_data)
            
            # 2. 数据探索
            self.explore_data()
            
            # 3. 数据清洗
            self.clean_data()
            
            # 4. 数据分析
            self.analyze_data()
            
            # 5. 数据可视化
            self.visualize_data()
            
            # 6. 生成报告
            report = self.generate_report()
            print("\n" + report)
            
            print("\n" + "=" * 80)
            print(" " * 25 + "分析完成！")
            print("=" * 80)
            print("\n生成的文件:")
            print("  - data/ecommerce_sales_2023.csv (原始数据)")
            print("  - data/ecommerce_sales_2023.xlsx (原始数据)")
            print("  - output/*.png (可视化图表)")
            print("  - output/analysis_report.txt (分析报告)")
            
        except Exception as e:
            logger.error(f"分析过程中出现错误: {str(e)}")
            raise


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='电商销售数据分析系统')
    parser.add_argument('--data', type=str, help='数据文件路径')
    parser.add_argument('--generate', action='store_true', help='生成新数据')
    
    args = parser.parse_args()
    
    # 创建分析系统并运行
    analytics = EcommerceAnalytics(data_path=args.data)
    analytics.run_full_analysis(generate_new_data=args.generate)


if __name__ == "__main__":
    main()
