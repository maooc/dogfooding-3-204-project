import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_ecommerce_data(num_records=10000, output_dir='data'):
    np.random.seed(42)
    random.seed(42)
    
    base_records = num_records - int(num_records * 0.01)
    duplicate_count = int(num_records * 0.01)
    
    start_date = datetime(2023, 1, 1)
    end_date = datetime(2023, 12, 31)
    date_range = (end_date - start_date).days
    
    product_categories = ['电子产品', '服装鞋帽', '食品饮料', '家居用品', '美妆护肤', '图书文具', '运动户外', '母婴用品']
    regions = ['华东', '华南', '华北', '华中', '西南', '西北', '东北']
    
    data = {
        '订单ID': [f'ORD{100000 + i:06d}' for i in range(base_records)],
        '用户ID': [f'USER{random.randint(1000, 5000):04d}' for _ in range(base_records)],
        '产品类别': np.random.choice(product_categories, base_records, p=[0.2, 0.18, 0.15, 0.12, 0.12, 0.08, 0.08, 0.07]),
        '销售金额': np.random.lognormal(mean=4, sigma=1.2, size=base_records).round(2),
        '购买数量': np.random.randint(1, 6, base_records),
        '购买时间': [start_date + timedelta(days=random.randint(0, date_range), 
                                            hours=random.randint(0, 23),
                                            minutes=random.randint(0, 59)) 
                     for _ in range(base_records)],
        '地区': np.random.choice(regions, base_records, p=[0.22, 0.18, 0.18, 0.15, 0.12, 0.08, 0.07]),
        '用户年龄': np.random.randint(18, 65, base_records),
        '用户性别': np.random.choice(['男', '女'], base_records, p=[0.45, 0.55])
    }
    
    df = pd.DataFrame(data)
    
    missing_mask = np.random.choice([True, False], size=df.shape, p=[0.05, 0.95])
    for col in df.columns:
        if col != '订单ID':
            df.loc[missing_mask[:, df.columns.get_loc(col)], col] = np.nan
    
    outliers_idx = np.random.choice(df.index, size=int(base_records * 0.02), replace=False)
    df.loc[outliers_idx, '销售金额'] = df.loc[outliers_idx, '销售金额'] * random.uniform(5, 15)
    
    duplicate_idx = np.random.choice(df.index, size=duplicate_count, replace=False)
    duplicates = df.loc[duplicate_idx].copy()
    df = pd.concat([df, duplicates], ignore_index=True)
    
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    csv_path = f'{output_dir}/ecommerce_sales_2023.csv'
    excel_path = f'{output_dir}/ecommerce_sales_2023.xlsx'
    json_path = f'{output_dir}/ecommerce_sales_2023.json'
    
    df.to_csv(csv_path, index=False, encoding='utf-8-sig')
    df.to_excel(excel_path, index=False)
    df.to_json(json_path, orient='records', force_ascii=False, indent=2)
    
    print(f"数据生成完成！")
    print(f"总记录数: {len(df)} (包含 {duplicate_count} 条重复值)")
    print(f"去重后有效订单: {len(df) - duplicate_count} 条")
    print(f"CSV文件: {csv_path}")
    print(f"Excel文件: {excel_path}")
    print(f"JSON文件: {json_path}")
    print(f"\n各列缺失值统计(约5%):")
    print(df.isnull().sum())
    
    return df

if __name__ == '__main__':
    generate_ecommerce_data()
