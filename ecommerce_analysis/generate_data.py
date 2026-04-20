"""
模拟电商销售数据生成器
生成包含订单ID、用户ID、产品类别、销售金额、购买时间、地区等字段的数据
数据量：10,000条订单记录
时间范围：2023年全年
包含约5%缺失值和异常值
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class EcommerceDataGenerator:
    """电商销售数据生成器"""
    
    # 定义数据生成参数
    CATEGORIES = {
        '电子产品': {'price_range': (500, 5000), 'popularity': 0.25},
        '服装鞋帽': {'price_range': (50, 800), 'popularity': 0.30},
        '食品饮料': {'price_range': (10, 200), 'popularity': 0.20},
        '家居用品': {'price_range': (30, 1000), 'popularity': 0.15},
        '美妆护肤': {'price_range': (50, 1500), 'popularity': 0.10}
    }
    
    REGIONS = {
        '华东': {'cities': ['上海', '杭州', '南京', '苏州', '无锡'], 'weight': 0.35},
        '华南': {'cities': ['广州', '深圳', '东莞', '佛山', '厦门'], 'weight': 0.25},
        '华北': {'cities': ['北京', '天津', '石家庄', '太原', '济南'], 'weight': 0.20},
        '西南': {'cities': ['成都', '重庆', '昆明', '贵阳', '拉萨'], 'weight': 0.10},
        '华中': {'cities': ['武汉', '长沙', '郑州', '南昌', '合肥'], 'weight': 0.07},
        '西北': {'cities': ['西安', '兰州', '乌鲁木齐', '银川', '西宁'], 'weight': 0.03}
    }
    
    PAYMENT_METHODS = {
        '支付宝': 0.45,
        '微信支付': 0.40,
        '银行卡': 0.10,
        '信用卡': 0.04,
        '货到付款': 0.01
    }
    
    ORDER_STATUS = {
        '已完成': 0.80,
        '已发货': 0.10,
        '待发货': 0.05,
        '已取消': 0.04,
        '退款中': 0.01
    }
    
    def __init__(self, n_records: int = 10000, missing_rate: float = 0.05, 
                 outlier_rate: float = 0.02, random_seed: int = 42):
        """
        初始化数据生成器
        
        Args:
            n_records: 记录数量
            missing_rate: 缺失值比例
            outlier_rate: 异常值比例
            random_seed: 随机种子
        """
        self.n_records = n_records
        self.missing_rate = missing_rate
        self.outlier_rate = outlier_rate
        self.random_seed = random_seed
        
        np.random.seed(random_seed)
        random.seed(random_seed)
        
        self.data = None
        
    def _generate_order_id(self, index: int) -> str:
        """生成订单ID"""
        date_prefix = '2023'
        return f"ORD{date_prefix}{str(index).zfill(6)}"
    
    def _generate_user_id(self, n_users: int = 5000) -> str:
        """生成用户ID"""
        user_num = random.randint(1, n_users)
        return f"USR{str(user_num).zfill(6)}"
    
    def _generate_category(self) -> str:
        """根据权重生成产品类别"""
        categories = list(self.CATEGORIES.keys())
        weights = [self.CATEGORIES[c]['popularity'] for c in categories]
        return np.random.choice(categories, p=weights)
    
    def _generate_product_info(self, category: str) -> dict:
        """生成产品信息"""
        price_range = self.CATEGORIES[category]['price_range']
        base_price = np.random.uniform(price_range[0], price_range[1])
        
        # 添加一些价格随机性
        discount = np.random.choice([1.0, 0.95, 0.9, 0.85, 0.8], p=[0.5, 0.2, 0.15, 0.1, 0.05])
        unit_price = round(base_price * discount, 2)
        quantity = np.random.randint(1, 6)
        
        # 产品名称
        product_names = {
            '电子产品': ['智能手机', '笔记本电脑', '平板电脑', '智能手表', '无线耳机', '相机', '游戏主机'],
            '服装鞋帽': ['连衣裙', 'T恤', '牛仔裤', '运动鞋', '外套', '衬衫', '休闲裤'],
            '食品饮料': ['进口牛奶', '有机水果', '零食礼包', '咖啡', '茶叶', '保健品', '红酒'],
            '家居用品': ['床上用品', '收纳盒', '厨具', '装饰品', '灯具', '清洁用品', '家具'],
            '美妆护肤': ['面霜', '口红', '香水', '护肤品套装', '彩妆', '洗发水', '面膜']
        }
        product_name = np.random.choice(product_names.get(category, ['商品']))
        
        return {
            'product_name': product_name,
            'unit_price': unit_price,
            'quantity': quantity,
            'total_amount': round(unit_price * quantity, 2)
        }
    
    def _generate_datetime(self) -> datetime:
        """生成购买时间（考虑季节性因素）"""
        # 2023年全年
        start_date = datetime(2023, 1, 1)
        end_date = datetime(2023, 12, 31, 23, 59, 59)
        
        # 生成随机日期
        days_range = (end_date - start_date).days
        random_days = random.randint(0, days_range)
        
        # 添加季节性权重（双11、618等购物节）
        month_weights = {
            1: 0.8, 2: 0.7, 3: 0.85, 4: 0.8, 5: 0.9, 6: 1.2,  # 618
            7: 0.85, 8: 0.9, 9: 0.95, 10: 0.9, 11: 1.3, 12: 1.1  # 双11、双12
        }
        
        base_date = start_date + timedelta(days=random_days)
        month = base_date.month
        
        # 在购物节月份增加订单概率
        if random.random() < (month_weights.get(month, 1.0) - 1.0):
            # 重新生成一个购物节附近的日期
            if month == 6:
                base_date = datetime(2023, 6, random.randint(15, 20))
            elif month == 11:
                base_date = datetime(2023, 11, random.randint(10, 12))
        
        # 随机时间（概率总和为1）
        hour = np.random.choice(range(24), p=[
            0.01, 0.01, 0.01, 0.01, 0.01, 0.02, 0.03, 0.04,  # 0-7点 (0.14)
            0.07, 0.07, 0.07, 0.07, 0.06, 0.06, 0.06, 0.06,  # 8-15点 (0.52)
            0.06, 0.06, 0.06, 0.05, 0.04, 0.03, 0.02, 0.02   # 16-23点 (0.34)
        ])
        minute = random.randint(0, 59)
        second = random.randint(0, 59)
        
        return base_date.replace(hour=hour, minute=minute, second=second)
    
    def _generate_region(self) -> dict:
        """生成地区信息"""
        regions = list(self.REGIONS.keys())
        weights = [self.REGIONS[r]['weight'] for r in regions]
        region = np.random.choice(regions, p=weights)
        city = np.random.choice(self.REGIONS[region]['cities'])
        
        return {'region': region, 'city': city}
    
    def _generate_payment(self) -> str:
        """生成支付方式"""
        methods = list(self.PAYMENT_METHODS.keys())
        weights = list(self.PAYMENT_METHODS.values())
        return np.random.choice(methods, p=weights)
    
    def _generate_status(self) -> str:
        """生成订单状态"""
        statuses = list(self.ORDER_STATUS.keys())
        weights = list(self.ORDER_STATUS.values())
        return np.random.choice(statuses, p=weights)
    
    def _add_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """添加缺失值 - 确保每列缺失率约5%"""
        df_missing = df.copy()
        
        # 随机选择要添加缺失值的列（排除订单ID和用户ID）
        columns_to_miss = ['product_name', 'category', 'unit_price', 'quantity', 
                          'total_amount', 'payment_method', 'status', 'city']
        
        for col in columns_to_miss:
            # 每列单独设置约5%的缺失值
            n_missing = int(self.n_records * self.missing_rate)
            missing_indices = np.random.choice(df_missing.index, size=n_missing, replace=False)
            df_missing.loc[missing_indices, col] = np.nan
        
        return df_missing
    
    def _add_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """添加异常值"""
        df_outliers = df.copy()
        
        # 在金额字段添加异常值
        n_outliers = int(self.n_records * self.outlier_rate)
        outlier_indices = np.random.choice(df_outliers.index, size=n_outliers, replace=False)
        
        # 异常高价格
        high_price_indices = outlier_indices[:n_outliers//2]
        df_outliers.loc[high_price_indices, 'unit_price'] = np.random.uniform(10000, 50000, len(high_price_indices))
        df_outliers.loc[high_price_indices, 'total_amount'] = (
            df_outliers.loc[high_price_indices, 'unit_price'] * 
            df_outliers.loc[high_price_indices, 'quantity']
        )
        
        # 异常大数量
        high_qty_indices = outlier_indices[n_outliers//2:]
        df_outliers.loc[high_qty_indices, 'quantity'] = np.random.randint(50, 200, len(high_qty_indices))
        df_outliers.loc[high_qty_indices, 'total_amount'] = (
            df_outliers.loc[high_qty_indices, 'unit_price'] * 
            df_outliers.loc[high_qty_indices, 'quantity']
        )
        
        return df_outliers
    
    def generate(self) -> pd.DataFrame:
        """
        生成完整的电商销售数据
        
        Returns:
            pd.DataFrame: 生成的数据
        """
        logger.info(f"开始生成 {self.n_records} 条电商销售数据...")
        
        records = []
        
        for i in range(self.n_records):
            # 基础信息
            order_id = self._generate_order_id(i + 1)
            user_id = self._generate_user_id()
            
            # 产品信息
            category = self._generate_category()
            product_info = self._generate_product_info(category)
            
            # 时间信息
            order_time = self._generate_datetime()
            
            # 地区信息
            region_info = self._generate_region()
            
            # 订单其他信息
            payment_method = self._generate_payment()
            status = self._generate_status()
            
            # 构建记录
            record = {
                'order_id': order_id,
                'user_id': user_id,
                'order_time': order_time,
                'category': category,
                'product_name': product_info['product_name'],
                'unit_price': product_info['unit_price'],
                'quantity': product_info['quantity'],
                'total_amount': product_info['total_amount'],
                'region': region_info['region'],
                'city': region_info['city'],
                'payment_method': payment_method,
                'status': status
            }
            
            records.append(record)
            
            if (i + 1) % 1000 == 0:
                logger.info(f"已生成 {i + 1} 条记录...")
        
        # 创建DataFrame
        df = pd.DataFrame(records)
        
        # 添加缺失值和异常值
        logger.info("添加缺失值和异常值...")
        df = self._add_missing_values(df)
        df = self._add_outliers(df)
        
        self.data = df
        
        # 输出统计信息
        logger.info(f"数据生成完成！")
        logger.info(f"总记录数: {len(df)}")
        logger.info(f"缺失值统计:\n{df.isnull().sum()}")
        logger.info(f"用户数量: {df['user_id'].nunique()}")
        logger.info(f"日期范围: {df['order_time'].min()} 至 {df['order_time'].max()}")
        logger.info(f"销售金额范围: {df['total_amount'].min():.2f} - {df['total_amount'].max():.2f}")
        
        return df
    
    def save(self, output_dir: str = 'data', filename: str = 'ecommerce_sales_2023.csv') -> str:
        """
        保存数据到文件 - 支持CSV、Excel、JSON格式
        
        Args:
            output_dir: 输出目录
            filename: 文件名
            
        Returns:
            str: 保存的文件路径
        """
        if self.data is None:
            raise ValueError("请先生成数据")
        
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        # 保存CSV格式
        filepath = output_path / filename
        self.data.to_csv(filepath, index=False, encoding='utf-8-sig')
        logger.info(f"数据已保存: {filepath}")
        
        # 保存Excel格式
        excel_path = output_path / filename.replace('.csv', '.xlsx')
        self.data.to_excel(excel_path, index=False, engine='openpyxl')
        logger.info(f"数据已保存: {excel_path}")
        
        # 保存JSON格式
        json_path = output_path / filename.replace('.csv', '.json')
        # 转换日期格式为字符串以便JSON序列化
        df_json = self.data.copy()
        for col in df_json.columns:
            if pd.api.types.is_datetime64_any_dtype(df_json[col]):
                df_json[col] = df_json[col].dt.strftime('%Y-%m-%d %H:%M:%S')
        df_json.to_json(json_path, orient='records', force_ascii=False, indent=2)
        logger.info(f"数据已保存: {json_path}")
        
        return str(filepath)
    
    def get_summary(self) -> dict:
        """获取数据摘要"""
        if self.data is None:
            return {}
        
        return {
            '总记录数': len(self.data),
            '总用户数': self.data['user_id'].nunique(),
            '总销售额': self.data['total_amount'].sum(),
            '平均订单金额': self.data['total_amount'].mean(),
            '日期范围': f"{self.data['order_time'].min()} 至 {self.data['order_time'].max()}",
            '缺失值比例': f"{(self.data.isnull().sum().sum() / (len(self.data) * len(self.data.columns)) * 100):.2f}%",
            '品类分布': self.data['category'].value_counts().to_dict(),
            '地区分布': self.data['region'].value_counts().to_dict()
        }


def main():
    """主函数"""
    print("=" * 60)
    print("电商销售数据生成器")
    print("=" * 60)
    
    # 创建数据生成器
    generator = EcommerceDataGenerator(
        n_records=10000,
        missing_rate=0.05,
        outlier_rate=0.02,
        random_seed=42
    )
    
    # 生成数据
    df = generator.generate()
    
    # 保存数据
    generator.save()
    
    # 输出摘要
    print("\n数据摘要:")
    print("-" * 60)
    summary = generator.get_summary()
    for key, value in summary.items():
        print(f"{key}: {value}")
    
    print("\n前5行数据预览:")
    print("-" * 60)
    print(df.head())
    
    print("\n数据生成完成！")
    return df


if __name__ == "__main__":
    main()
