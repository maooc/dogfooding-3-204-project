import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

class DataGenerator:
    def __init__(self, seed: int = 42):
        np.random.seed(seed)
        random.seed(seed)
        
        self.product_categories = [
            '电子产品', '服装', '食品', '家居用品', '美妆护肤',
            '运动户外', '图书文具', '母婴用品', '数码配件', '家用电器'
        ]
        
        self.regions = [
            '北京', '上海', '广州', '深圳', '杭州',
            '成都', '武汉', '南京', '西安', '重庆',
            '天津', '苏州', '长沙', '郑州', '青岛'
        ]
        
        self.payment_methods = ['支付宝', '微信支付', '银行卡', '信用卡', '货到付款']
        self.order_status = ['已完成', '已发货', '待发货', '已取消', '退货中']
        
    def generate_order_id(self, index: int) -> str:
        return f"ORD{str(index).zfill(8)}"
    
    def generate_user_id(self) -> str:
        return f"U{random.randint(10000, 99999)}"
    
    def generate_random_datetime(self, start_date: datetime, end_date: datetime) -> datetime:
        time_delta = end_date - start_date
        random_days = random.randint(0, time_delta.days)
        random_seconds = random.randint(0, 86399)
        return start_date + timedelta(days=random_days, seconds=random_seconds)
    
    def generate_sales_amount(self, category: str) -> float:
        base_prices = {
            '电子产品': (500, 8000),
            '服装': (50, 1000),
            '食品': (10, 500),
            '家居用品': (30, 2000),
            '美妆护肤': (50, 1500),
            '运动户外': (100, 3000),
            '图书文具': (10, 200),
            '母婴用品': (30, 800),
            '数码配件': (20, 500),
            '家用电器': (200, 5000)
        }
        
        min_price, max_price = base_prices.get(category, (50, 1000))
        amount = np.random.uniform(min_price, max_price)
        return round(amount, 2)
    
    def introduce_missing_values(self, df: pd.DataFrame, missing_rate: float = 0.05) -> pd.DataFrame:
        df_missing = df.copy()
        total_cells = df.shape[0] * df.shape[1]
        missing_cells = int(total_cells * missing_rate)
        
        columns_to_affect = ['销售金额', '地区', '产品类别', '支付方式']
        
        for _ in range(missing_cells):
            row_idx = random.randint(0, df.shape[0] - 1)
            col_idx = random.choice(columns_to_affect)
            df_missing.loc[row_idx, col_idx] = np.nan
            
        return df_missing
    
    def introduce_outliers(self, df: pd.DataFrame, outlier_rate: float = 0.01) -> pd.DataFrame:
        df_outliers = df.copy()
        num_outliers = int(df.shape[0] * outlier_rate)
        
        outlier_indices = random.sample(range(df.shape[0]), num_outliers)
        
        for idx in outlier_indices:
            if random.random() > 0.5:
                df_outliers.loc[idx, '销售金额'] = df.loc[idx, '销售金额'] * random.uniform(10, 50)
            else:
                df_outliers.loc[idx, '销售金额'] = df.loc[idx, '销售金额'] * random.uniform(0.01, 0.1)
                
        return df_outliers
    
    def generate_data(self, num_records: int = 10000, 
                      start_date: str = '2023-01-01',
                      end_date: str = '2023-12-31',
                      missing_rate: float = 0.05,
                      outlier_rate: float = 0.01) -> pd.DataFrame:
        
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        end_dt = datetime.strptime(end_date, '%Y-%m-%d')
        
        data = []
        
        user_pool = [self.generate_user_id() for _ in range(2000)]
        
        for i in range(num_records):
            category = random.choice(self.product_categories)
            region = random.choice(self.regions)
            order_time = self.generate_random_datetime(start_dt, end_dt)
            
            record = {
                '订单ID': self.generate_order_id(i + 1),
                '用户ID': random.choice(user_pool),
                '产品类别': category,
                '销售金额': self.generate_sales_amount(category),
                '购买时间': order_time,
                '地区': region,
                '支付方式': random.choice(self.payment_methods),
                '订单状态': random.choices(
                    self.order_status,
                    weights=[0.7, 0.15, 0.08, 0.05, 0.02]
                )[0],
                '购买数量': random.randint(1, 10),
                '用户评分': random.choices(
                    [1, 2, 3, 4, 5],
                    weights=[0.05, 0.1, 0.2, 0.35, 0.3]
                )[0]
            }
            data.append(record)
        
        df = pd.DataFrame(data)
        
        df = self.introduce_missing_values(df, missing_rate)
        df = self.introduce_outliers(df, outlier_rate)
        
        return df
    
    def save_data(self, df: pd.DataFrame, output_dir: str = 'ecommerce_analysis/data',
                  formats: list = ['csv', 'excel', 'json']):
        
        os.makedirs(output_dir, exist_ok=True)
        
        if 'csv' in formats:
            csv_path = os.path.join(output_dir, 'sales_data.csv')
            df.to_csv(csv_path, index=False, encoding='utf-8-sig')
            print(f"CSV文件已保存: {csv_path}")
            
        if 'excel' in formats:
            excel_path = os.path.join(output_dir, 'sales_data.xlsx')
            df.to_excel(excel_path, index=False, engine='openpyxl')
            print(f"Excel文件已保存: {excel_path}")
            
        if 'json' in formats:
            json_path = os.path.join(output_dir, 'sales_data.json')
            df.to_json(json_path, orient='records', force_ascii=False, date_format='iso')
            print(f"JSON文件已保存: {json_path}")

def main():
    generator = DataGenerator(seed=42)
    
    print("正在生成模拟销售数据...")
    df = generator.generate_data(
        num_records=10000,
        start_date='2023-01-01',
        end_date='2023-12-31',
        missing_rate=0.05,
        outlier_rate=0.01
    )
    
    print(f"\n数据生成完成！")
    print(f"数据形状: {df.shape}")
    print(f"\n数据预览:")
    print(df.head())
    print(f"\n缺失值统计:")
    print(df.isnull().sum())
    print(f"\n数据类型:")
    print(df.dtypes)
    
    generator.save_data(df, formats=['csv', 'excel', 'json'])

if __name__ == '__main__':
    main()
