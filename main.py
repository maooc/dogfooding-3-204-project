import os
import warnings
warnings.filterwarnings('ignore')

from src import DataLoader, DataCleaner, SalesAnalyzer, SalesVisualizer


def main():
    print("=" * 70)
    print("电商销售数据分析项目")
    print("=" * 70)

    os.makedirs('data', exist_ok=True)
    os.makedirs('output', exist_ok=True)

    print("\n1. 生成模拟数据...")
    print("-" * 50)
    from generate_data import generate_ecommerce_data
    df_raw = generate_ecommerce_data(num_records=10000)

    print("\n2. 数据加载与验证...")
    print("-" * 50)
    loader = DataLoader()
    df = loader.load_data('data/ecommerce_sales_2023.csv')
    loader.show_basic_info()

    print("\n3. 数据清洗...")
    print("-" * 50)
    cleaner = DataCleaner(df)

    print("\n3.1 处理重复值...")
    cleaner.remove_duplicates()

    print("\n3.2 处理缺失值...")
    cleaner.handle_missing_values(strategy='auto')

    print("\n3.3 转换数据类型...")
    cleaner.convert_data_types({
        '购买时间': 'datetime',
        '销售金额': 'float64',
        '购买数量': 'int64',
        '用户年龄': 'int64'
    })

    print("\n3.4 处理异常值...")
    cleaner.handle_outliers(['销售金额'], method='cap', detect_method='iqr')

    cleaned_df = cleaner.get_cleaned_data()
    print(f"\n清洗后数据形状: {cleaned_df.shape}")
    cleaner.save_cleaned_data('data/cleaned_sales_data.csv')

    print("\n4. 数据分析...")
    print("-" * 50)
    analyzer = SalesAnalyzer(cleaned_df)

    print("\n4.1 描述性统计分析:")
    stats = analyzer.descriptive_stats(['销售金额', '购买数量', '用户年龄'])
    print(stats)

    print("\n4.2 打印分析摘要报告:")
    analyzer.print_summary_report()

    print("\n4.3 产品类别表现分析:")
    category_perf = analyzer.category_performance('产品类别', '销售金额')
    print(category_perf)

    print("\n4.4 地区销售分析:")
    region_perf = analyzer.region_analysis('地区', '销售金额')
    print(region_perf)

    print("\n4.5 时间序列分析(月度):")
    ts_analysis = analyzer.time_series_analysis('购买时间', '销售金额', freq='M')
    print(ts_analysis[['sum', 'count', 'growth_rate']])

    print("\n4.6 相关性分析:")
    corr_matrix = analyzer.correlation_analysis()
    print(corr_matrix)

    print("\n4.7 数据透视表(地区 x 产品类别):")
    pivot = analyzer.create_pivot_table(
        index='地区',
        columns='产品类别',
        values='销售金额',
        aggfunc='sum'
    )
    print(pivot)

    print("\n4.8 用户行为模式分析:")
    behavior = analyzer.user_behavior_analysis('用户ID', '购买时间', '销售金额')
    analyzer.print_user_behavior_report(behavior)

    print("\n5. 数据可视化...")
    print("-" * 50)
    visualizer = SalesVisualizer(cleaned_df, output_dir='output')

    print("\n5.1 生成销售趋势图...")
    visualizer.sales_trend(
        date_col='购买时间',
        value_col='销售金额',
        title='2023年电商月度销售趋势',
        filename='sales_trend_monthly.png',
        show=False
    )

    category_visualizer = SalesVisualizer(category_perf.reset_index(), output_dir='output')
    category_visualizer.bar_chart(
        x='产品类别',
        y='销售总额',
        title='各产品类别销售总额对比',
        xlabel='产品类别',
        ylabel='销售总额 (元)',
        figsize=(14, 6),
        filename='category_sales_bar.png',
        show=False
    )

    print("5.2 生成地区销售占比饼图...")
    region_visualizer = SalesVisualizer(region_perf.reset_index(), output_dir='output')
    region_visualizer.pie_chart(
        values='地区销售额',
        labels='地区',
        title='各地区销售额占比',
        figsize=(10, 8),
        filename='region_sales_pie.png',
        show=False
    )

    print("5.3 生成相关性热力图...")
    visualizer.heatmap(
        corr_matrix,
        title='销售数据相关性热力图',
        filename='correlation_heatmap.png',
        show=False
    )

    print("5.4 生成箱线图...")
    visualizer.box_plot(
        columns=['销售金额', '购买数量'],
        title='销售金额与购买数量分布箱线图',
        filename='sales_boxplot.png',
        show=False
    )

    ts_monthly = ts_analysis.reset_index()
    ts_monthly['购买时间'] = ts_monthly['购买时间'].dt.strftime('%Y-%m')
    
    visualizer2 = SalesVisualizer(ts_monthly, output_dir='output')
    visualizer2.line_chart(
        x='购买时间',
        y='sum',
        title='月度销售趋势折线图',
        xlabel='月份',
        ylabel='销售额 (元)',
        figsize=(14, 6),
        filename='monthly_trend_line.png',
        show=False
    )

    print("\n" + "=" * 70)
    print("数据分析完成！")
    print("=" * 70)
    print(f"\n输出文件位置:")
    print(f"  - 原始数据: data/ecommerce_sales_2023.csv/.xlsx/.json")
    print(f"  - 清洗后数据: data/cleaned_sales_data.csv")
    print(f"  - 图表文件: output/ 目录下")
    print("\n主要发现:")
    print(f"  1. 总销售额: ¥{cleaned_df['销售金额'].sum():,.2f}")
    print(f"  2. 最畅销品类: {category_perf.index[0]}")
    print(f"  3. 销售额最高地区: {region_perf.index[0]}")
    print("=" * 70)


if __name__ == '__main__':
    main()
