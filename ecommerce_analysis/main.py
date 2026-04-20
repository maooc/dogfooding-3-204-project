import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_loader import DataLoader
from data_cleaner import DataCleaner
from analyzer import DataAnalyzer
from visualizer import DataVisualizer
from generate_data import DataGenerator

class EcommerceAnalysisPipeline:
    def __init__(self, data_dir: str = 'ecommerce_analysis/data',
                 output_dir: str = 'ecommerce_analysis/output'):
        self.data_dir = data_dir
        self.output_dir = output_dir
        
        self.loader = DataLoader()
        self.cleaner = None
        self.analyzer = None
        self.visualizer = None
        
        self.raw_data = None
        self.cleaned_data = None
        self.analysis_results = None
        
    def generate_sample_data(self, num_records: int = 10000) -> None:
        print("\n" + "="*60)
        print("步骤 1: 生成模拟数据")
        print("="*60)
        
        generator = DataGenerator(seed=42)
        self.raw_data = generator.generate_data(
            num_records=num_records,
            start_date='2023-01-01',
            end_date='2023-12-31',
            missing_rate=0.05,
            outlier_rate=0.01
        )
        generator.save_data(self.raw_data, self.data_dir, formats=['csv', 'excel', 'json'])
        
        print(f"✓ 已生成 {len(self.raw_data)} 条模拟数据")
        
    def load_data(self, file_path: str = None, file_type: str = 'csv') -> None:
        print("\n" + "="*60)
        print("步骤 2: 加载数据")
        print("="*60)
        
        if file_path is None:
            file_path = os.path.join(self.data_dir, f'sales_data.{file_type}')
        
        if file_type == 'csv':
            self.raw_data = self.loader.load_csv(file_path)
        elif file_type == 'excel':
            self.raw_data = self.loader.load_excel(file_path)
        elif file_type == 'json':
            self.raw_data = self.loader.load_json(file_path)
        else:
            raise ValueError(f"不支持的文件类型: {file_type}")
        
        self.loader.display_info(self.raw_data)
        
        validation = self.loader.validate_data(self.raw_data)
        print(f"\n数据验证结果:")
        print(f"  - 有效性: {'✓ 通过' if validation['is_valid'] else '✗ 失败'}")
        if validation['errors']:
            print(f"  - 错误: {validation['errors']}")
        if validation['warnings']:
            print(f"  - 警告: {validation['warnings']}")
            
    def clean_data(self) -> None:
        print("\n" + "="*60)
        print("步骤 3: 数据清洗")
        print("="*60)
        
        if self.raw_data is None:
            raise ValueError("请先加载数据")
        
        self.cleaner = DataCleaner(self.raw_data)
        
        print("\n处理缺失值...")
        self.cleaner.handle_missing_values(method='median', columns=['销售金额'])
        self.cleaner.handle_missing_values(method='mode', columns=['地区', '产品类别', '支付方式'])
        
        print("处理重复值...")
        self.cleaner.handle_duplicates(subset=['订单ID'], keep='first', method='drop')
        
        print("检测并处理异常值...")
        outliers_info = self.cleaner.detect_outliers('销售金额', method='iqr')
        print(f"  - 检测到 {outliers_info['outliers_count']} 个异常值 ({outliers_info['outliers_percentage']:.2f}%)")
        self.cleaner.handle_outliers('销售金额', method='iqr', action='cap')
        
        print("数据类型转换...")
        self.cleaner.convert_data_types('购买时间', 'datetime')
        self.cleaner.convert_data_types('产品类别', 'category')
        self.cleaner.convert_data_types('地区', 'category')
        
        self.cleaned_data = self.cleaner.get_data()
        
        self.cleaner.display_cleaning_summary()
        
    def analyze_data(self) -> None:
        print("\n" + "="*60)
        print("步骤 4: 数据分析")
        print("="*60)
        
        if self.cleaned_data is None:
            raise ValueError("请先清洗数据")
        
        self.analyzer = DataAnalyzer(self.cleaned_data)
        
        print("\n【描述性统计分析】")
        desc_stats = self.analyzer.descriptive_statistics()
        print(desc_stats.to_string())
        
        print("\n【销售分析】")
        self.analysis_results = self.analyzer.sales_analysis()
        print(f"  总销售额: ¥{self.analysis_results['total_sales']:,.2f}")
        print(f"  总订单数: {self.analysis_results['total_orders']}")
        print(f"  平均订单金额: ¥{self.analysis_results['average_order_value']:,.2f}")
        
        print("\n【用户行为分析】")
        user_analysis = self.analyzer.user_behavior_analysis()
        print(f"  总用户数: {user_analysis['total_users']}")
        print(f"  人均订单数: {user_analysis['avg_orders_per_user']:.2f}")
        print(f"  人均消费: ¥{user_analysis['avg_spent_per_user']:,.2f}")
        
        print("\n【产品表现分析】")
        product_analysis = self.analyzer.product_performance_analysis()
        print("\n  TOP5 销售类别:")
        for _, row in product_analysis['best_selling'].iterrows():
            print(f"    - {row['产品类别']}: ¥{row['销售金额_sum']:,.2f}")
        
        print("\n【地区分析】")
        regional_analysis = self.analyzer.regional_analysis()
        print("\n  TOP5 销售地区:")
        for _, row in regional_analysis['top_regions'].iterrows():
            print(f"    - {row['地区']}: ¥{row['销售金额_sum']:,.2f}")
        
        print("\n【相关性分析】")
        correlation = self.analyzer.correlation_analysis()
        print(correlation.round(3).to_string())
    
    def visualize_sales_trends(self) -> None:
        print("\n" + "-"*40)
        print("主线一：销售趋势分析")
        print("-"*40)
        
        print("\n[折线图] 月度销售趋势...")
        self.visualizer.sales_trend_plot(
            title='2023年月度销售趋势',
            figsize=(12, 5)
        )
        self.visualizer.save_figure('01_sales_trend_line.png')
        self.visualizer.close_figure()
        
        print("[柱状图] 月度销售对比...")
        monthly_sales = self.analysis_results['monthly_sales']
        self.visualizer.bar_plot(
            x=monthly_sales['year_month'].tolist(),
            y=monthly_sales['销售金额'].tolist(),
            title='2023年各月销售额对比',
            xlabel='月份',
            ylabel='销售额 (元)',
            figsize=(14, 5),
            show_values=True
        )
        self.visualizer.save_figure('02_sales_trend_bar.png')
        self.visualizer.close_figure()
        
        print("[饼图] 季度销售占比...")
        self.cleaned_data['季度'] = self.cleaned_data['购买时间'].dt.quarter
        quarterly_sales = self.cleaned_data.groupby('季度')['销售金额'].sum()
        self.visualizer.pie_chart(
            values=quarterly_sales.values.tolist(),
            labels=[f'Q{q}' for q in quarterly_sales.index.tolist()],
            title='各季度销售额占比',
            figsize=(8, 8)
        )
        self.visualizer.save_figure('03_sales_quarterly_pie.png')
        self.visualizer.close_figure()
        
        print("✓ 销售趋势图表已生成")
    
    def visualize_user_behavior(self) -> None:
        print("\n" + "-"*40)
        print("主线二：用户行为模式分析")
        print("-"*40)
        
        print("\n[饼图] 用户价值分层分布...")
        self.visualizer.user_segment_plot(title='用户价值分层分布')
        self.visualizer.save_figure('04_user_segments_pie.png')
        self.visualizer.close_figure()
        
        print("[直方图] 用户消费金额分布...")
        user_spending = self.cleaned_data.groupby('用户ID')['销售金额'].sum()
        self.visualizer.histogram(
            data=user_spending,
            title='用户消费金额分布',
            xlabel='消费金额 (元)',
            bins=50,
            show_kde=False,
            show_mean=True
        )
        self.visualizer.save_figure('05_user_spending_hist.png')
        self.visualizer.close_figure()
        
        print("[散点图] 用户订单数与消费金额关系...")
        user_stats = self.cleaned_data.groupby('用户ID').agg({
            '销售金额': ['sum', 'count', 'mean']
        }).reset_index()
        user_stats.columns = ['用户ID', '总消费', '订单数', '平均订单金额']
        self.visualizer.scatter_plot(
            x=user_stats['订单数'].tolist(),
            y=user_stats['总消费'].tolist(),
            title='用户订单数与总消费金额关系',
            xlabel='订单数',
            ylabel='总消费金额 (元)',
            figsize=(10, 6),
            alpha=0.5
        )
        self.visualizer.save_figure('06_user_orders_scatter.png')
        self.visualizer.close_figure()
        
        print("[箱线图] 不同用户评分的消费金额分布...")
        rating_amounts = [
            self.cleaned_data[self.cleaned_data['用户评分'] == rating]['销售金额'].values
            for rating in sorted(self.cleaned_data['用户评分'].unique())
        ]
        self.visualizer.box_plot(
            data=rating_amounts,
            title='不同评分下的订单金额分布',
            xlabel='用户评分',
            ylabel='订单金额 (元)'
        )
        self.visualizer.save_figure('07_user_rating_boxplot.png')
        self.visualizer.close_figure()
        
        print("✓ 用户行为图表已生成")
    
    def visualize_product_performance(self) -> None:
        print("\n" + "-"*40)
        print("主线三：产品表现分析")
        print("-"*40)
        
        print("\n[柱状图] 产品类别销售排名...")
        self.visualizer.category_sales_plot(title='产品类别销售排名')
        self.visualizer.save_figure('08_product_sales_bar.png')
        self.visualizer.close_figure()
        
        print("[饼图] 产品类别销售占比...")
        category_sales = self.cleaned_data.groupby('产品类别')['销售金额'].sum().sort_values(ascending=False)
        self.visualizer.pie_chart(
            values=category_sales.values.tolist(),
            labels=category_sales.index.tolist(),
            title='产品类别销售占比',
            figsize=(10, 8)
        )
        self.visualizer.save_figure('09_product_category_pie.png')
        self.visualizer.close_figure()
        
        print("[箱线图] 各产品类别订单金额分布...")
        category_amounts = [
            self.cleaned_data[self.cleaned_data['产品类别'] == cat]['销售金额'].values
            for cat in self.cleaned_data['产品类别'].unique()
        ]
        self.visualizer.box_plot(
            data=category_amounts,
            title='各产品类别订单金额分布',
            xlabel='产品类别',
            ylabel='订单金额 (元)'
        )
        self.visualizer.save_figure('10_product_boxplot.png')
        self.visualizer.close_figure()
        
        print("[小提琴图] 产品类别评分分布...")
        rating_by_category = [
            self.cleaned_data[self.cleaned_data['产品类别'] == cat]['用户评分'].dropna().values
            for cat in self.cleaned_data['产品类别'].unique()
        ]
        self.visualizer.violin_plot(
            data=rating_by_category,
            title='各产品类别用户评分分布',
            xlabel='产品类别',
            ylabel='用户评分'
        )
        self.visualizer.save_figure('11_product_rating_violin.png')
        self.visualizer.close_figure()
        
        print("✓ 产品表现图表已生成")
    
    def visualize_advanced_charts(self) -> None:
        print("\n" + "-"*40)
        print("高级图表与综合分析")
        print("-"*40)
        
        print("\n[热力图] 相关性分析...")
        numeric_cols = self.cleaned_data.select_dtypes(include=['int64', 'float64']).columns
        corr_matrix = self.cleaned_data[numeric_cols].corr()
        self.visualizer.heatmap(corr_matrix, title='数值特征相关性热力图')
        self.visualizer.save_figure('12_correlation_heatmap.png')
        self.visualizer.close_figure()
        
        print("[散点图] 订单金额与购买数量关系...")
        self.visualizer.scatter_plot(
            x='购买数量',
            y='销售金额',
            title='订单金额与购买数量关系',
            xlabel='购买数量',
            ylabel='订单金额 (元)',
            alpha=0.5
        )
        self.visualizer.save_figure('13_amount_quantity_scatter.png')
        self.visualizer.close_figure()
        
        print("[多子图布局] 销售综合分析...")
        self.visualizer.subplots_grid(
            plots_config=[
                {
                    'type': 'bar',
                    'data': {
                        'x': self.analysis_results['sales_by_category']['产品类别'].head(5).tolist(),
                        'y': self.analysis_results['sales_by_category']['销售金额_sum'].head(5).tolist()
                    },
                    'title': 'TOP5产品类别销售额',
                    'xlabel': '产品类别',
                    'ylabel': '销售额'
                },
                {
                    'type': 'pie',
                    'data': {
                        'values': self.analysis_results['sales_by_region']['销售金额_sum'].head(5).tolist(),
                        'labels': self.analysis_results['sales_by_region']['地区'].head(5).tolist()
                    },
                    'title': 'TOP5地区销售占比'
                },
                {
                    'type': 'line',
                    'data': {
                        'x': self.analysis_results['monthly_sales']['year_month'].tolist(),
                        'y': self.analysis_results['monthly_sales']['销售金额'].tolist()
                    },
                    'title': '月度销售趋势',
                    'xlabel': '月份',
                    'ylabel': '销售额'
                },
                {
                    'type': 'hist',
                    'data': {
                        'values': self.cleaned_data['销售金额'].tolist()
                    },
                    'title': '订单金额分布',
                    'xlabel': '金额',
                    'ylabel': '频数',
                    'bins': 30
                }
            ],
            title='电商销售综合分析',
            figsize=(14, 10),
            ncols=2
        )
        self.visualizer.save_figure('14_multi_subplots.png')
        self.visualizer.close_figure()
        
        print("[综合仪表板]...")
        self.visualizer.create_dashboard(figsize=(16, 12))
        self.visualizer.save_figure('15_dashboard.png')
        self.visualizer.close_figure()
        
        print("✓ 高级图表已生成")
    
    def visualize_data(self) -> None:
        print("\n" + "="*60)
        print("步骤 5: 数据可视化")
        print("="*60)
        
        if self.cleaned_data is None:
            raise ValueError("请先清洗数据")
        
        self.visualizer = DataVisualizer(self.cleaned_data)
        self.visualizer.set_output_dir(self.output_dir)
        
        self.visualize_sales_trends()
        self.visualize_user_behavior()
        self.visualize_product_performance()
        self.visualize_advanced_charts()
        
        print(f"\n✓ 所有图表已保存到: {self.output_dir}/")
        
    def run_full_pipeline(self, generate_data: bool = True) -> None:
        print("\n" + "="*70)
        print("电商销售数据分析 - 完整流程")
        print("="*70)
        
        try:
            if generate_data:
                self.generate_sample_data(num_records=10000)
            else:
                self.load_data()
            
            self.clean_data()
            self.analyze_data()
            self.visualize_data()
            
            print("\n" + "="*70)
            print("分析完成！")
            print("="*70)
            print(f"\n输出文件位置: {self.output_dir}/")
            print("\n生成的图表:")
            for file in sorted(os.listdir(self.output_dir)):
                if file.endswith('.png'):
                    print(f"  - {file}")
                    
        except Exception as e:
            print(f"\n错误: {str(e)}")
            import traceback
            traceback.print_exc()
            
    def export_analysis_report(self, filename: str = 'analysis_report.txt') -> str:
        if self.analyzer is None:
            raise ValueError("请先执行数据分析")
        
        report_path = os.path.join(self.output_dir, filename)
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("电商销售数据分析报告\n")
            f.write("="*70 + "\n\n")
            
            f.write("一、数据概览\n")
            f.write("-"*40 + "\n")
            f.write(f"数据时间范围: 2023-01-01 至 2023-12-31\n")
            f.write(f"总订单数: {self.analysis_results['total_orders']}\n")
            f.write(f"总销售额: ¥{self.analysis_results['total_sales']:,.2f}\n")
            f.write(f"平均订单金额: ¥{self.analysis_results['average_order_value']:,.2f}\n\n")
            
            f.write("二、销售趋势分析\n")
            f.write("-"*40 + "\n")
            f.write("月度销售趋势:\n")
            for _, row in self.analysis_results['monthly_sales'].iterrows():
                f.write(f"  {row['year_month']}: ¥{row['销售金额']:,.2f}\n")
            f.write("\n")
            
            f.write("三、用户行为分析\n")
            f.write("-"*40 + "\n")
            user_analysis = self.analyzer.user_behavior_analysis()
            f.write(f"总用户数: {user_analysis['total_users']}\n")
            f.write(f"人均订单数: {user_analysis['avg_orders_per_user']:.2f}\n")
            f.write(f"人均消费: ¥{user_analysis['avg_spent_per_user']:,.2f}\n\n")
            
            f.write("四、产品表现分析\n")
            f.write("-"*40 + "\n")
            for i, (_, row) in enumerate(self.analysis_results['sales_by_category'].iterrows(), 1):
                f.write(f"{i}. {row['产品类别']}: ¥{row['销售金额_sum']:,.2f} ({row['销售金额_count']} 单)\n")
            f.write("\n")
            
            f.write("五、地区销售排名\n")
            f.write("-"*40 + "\n")
            for i, (_, row) in enumerate(self.analysis_results['sales_by_region'].iterrows(), 1):
                f.write(f"{i}. {row['地区']}: ¥{row['销售金额_sum']:,.2f} ({row['销售金额_count']} 单)\n")
            f.write("\n")
            
            f.write("="*70 + "\n")
            f.write("报告生成完成\n")
            f.write("="*70 + "\n")
        
        print(f"分析报告已导出: {report_path}")
        return report_path


def main():
    pipeline = EcommerceAnalysisPipeline()
    
    pipeline.run_full_pipeline(generate_data=True)
    
    pipeline.export_analysis_report()


if __name__ == '__main__':
    main()
