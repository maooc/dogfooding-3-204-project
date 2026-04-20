import pandas as pd
import os
from typing import Optional, Union
import warnings

warnings.filterwarnings('ignore')

class DataLoader:
    def __init__(self):
        self.data = None
        self.file_path = None
        self.file_type = None
        
    def load_csv(self, file_path: str, encoding: str = 'utf-8-sig', 
                 parse_dates: Optional[list] = None, **kwargs) -> pd.DataFrame:
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"文件不存在: {file_path}")
            
            if parse_dates is None:
                parse_dates = ['购买时间']
            
            self.data = pd.read_csv(file_path, encoding=encoding, parse_dates=parse_dates, **kwargs)
            self.file_path = file_path
            self.file_type = 'csv'
            
            print(f"成功加载CSV文件: {file_path}")
            return self.data
            
        except Exception as e:
            raise Exception(f"加载CSV文件失败: {str(e)}")
    
    def load_excel(self, file_path: str, sheet_name: Union[str, int] = 0,
                   parse_dates: Optional[list] = None, **kwargs) -> pd.DataFrame:
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"文件不存在: {file_path}")
            
            if parse_dates is None:
                parse_dates = ['购买时间']
            
            self.data = pd.read_excel(file_path, sheet_name=sheet_name, 
                                      parse_dates=parse_dates, **kwargs)
            self.file_path = file_path
            self.file_type = 'excel'
            
            print(f"成功加载Excel文件: {file_path}")
            return self.data
            
        except Exception as e:
            raise Exception(f"加载Excel文件失败: {str(e)}")
    
    def load_json(self, file_path: str, orient: str = 'records',
                  convert_dates: Optional[list] = None, **kwargs) -> pd.DataFrame:
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"文件不存在: {file_path}")
            
            self.data = pd.read_json(file_path, orient=orient, convert_dates=convert_dates, **kwargs)
            
            if '购买时间' in self.data.columns:
                self.data['购买时间'] = pd.to_datetime(self.data['购买时间'])
            
            self.file_path = file_path
            self.file_type = 'json'
            
            print(f"成功加载JSON文件: {file_path}")
            return self.data
            
        except Exception as e:
            raise Exception(f"加载JSON文件失败: {str(e)}")
    
    def load_data(self, file_path: str, **kwargs) -> pd.DataFrame:
        _, ext = os.path.splitext(file_path)
        ext = ext.lower()
        
        loaders = {
            '.csv': self.load_csv,
            '.xlsx': self.load_excel,
            '.xls': self.load_excel,
            '.json': self.load_json
        }
        
        if ext not in loaders:
            raise ValueError(f"不支持的文件格式: {ext}。支持的格式: {list(loaders.keys())}")
        
        return loaders[ext](file_path, **kwargs)
    
    def validate_data(self, df: Optional[pd.DataFrame] = None) -> dict:
        if df is None:
            df = self.data
            
        if df is None:
            raise ValueError("没有可验证的数据，请先加载数据")
        
        validation_result = {
            'is_valid': True,
            'errors': [],
            'warnings': [],
            'statistics': {}
        }
        
        required_columns = ['订单ID', '用户ID', '销售金额', '购买时间']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            validation_result['is_valid'] = False
            validation_result['errors'].append(f"缺少必需列: {missing_columns}")
        
        if '订单ID' in df.columns:
            duplicate_ids = df['订单ID'].duplicated().sum()
            if duplicate_ids > 0:
                validation_result['warnings'].append(f"发现 {duplicate_ids} 个重复的订单ID")
        
        if '销售金额' in df.columns:
            negative_amounts = (df['销售金额'] < 0).sum()
            if negative_amounts > 0:
                validation_result['warnings'].append(f"发现 {negative_amounts} 条负数销售金额记录")
        
        validation_result['statistics'] = {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'missing_values': df.isnull().sum().to_dict(),
            'missing_percentage': (df.isnull().sum() / len(df) * 100).to_dict(),
            'memory_usage': f"{df.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB"
        }
        
        return validation_result
    
    def get_data_info(self, df: Optional[pd.DataFrame] = None) -> dict:
        if df is None:
            df = self.data
            
        if df is None:
            raise ValueError("没有可展示的数据，请先加载数据")
        
        info = {
            'shape': df.shape,
            'columns': list(df.columns),
            'data_types': df.dtypes.to_dict(),
            'missing_values': df.isnull().sum().to_dict(),
            'missing_percentage': (df.isnull().sum() / len(df) * 100).round(2).to_dict(),
            'numeric_stats': {},
            'categorical_stats': {}
        }
        
        numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
        for col in numeric_cols:
            info['numeric_stats'][col] = {
                'min': df[col].min(),
                'max': df[col].max(),
                'mean': df[col].mean(),
                'median': df[col].median(),
                'std': df[col].std()
            }
        
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns
        for col in categorical_cols:
            info['categorical_stats'][col] = {
                'unique_count': df[col].nunique(),
                'top_value': df[col].mode().iloc[0] if not df[col].mode().empty else None,
                'top_frequency': df[col].value_counts().iloc[0] if not df[col].value_counts().empty else 0
            }
        
        return info
    
    def display_info(self, df: Optional[pd.DataFrame] = None) -> None:
        if df is None:
            df = self.data
            
        if df is None:
            print("没有可展示的数据，请先加载数据")
            return
        
        print("=" * 60)
        print("数据基本信息")
        print("=" * 60)
        print(f"\n数据形状: {df.shape[0]} 行 × {df.shape[1]} 列")
        
        print(f"\n列名:")
        for i, col in enumerate(df.columns, 1):
            print(f"  {i}. {col} ({df[col].dtype})")
        
        print(f"\n缺失值统计:")
        missing = df.isnull().sum()
        missing_pct = (missing / len(df) * 100).round(2)
        for col in df.columns:
            if missing[col] > 0:
                print(f"  {col}: {missing[col]} ({missing_pct[col]}%)")
        
        if missing.sum() == 0:
            print("  无缺失值")
        
        print(f"\n数据预览 (前5行):")
        print(df.head().to_string())
        
        print(f"\n数值列统计摘要:")
        print(df.describe().round(2).to_string())
        
        print("=" * 60)
    
    def get_data(self) -> Optional[pd.DataFrame]:
        return self.data
    
    def sample_data(self, n: int = 5, random_state: Optional[int] = None) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("没有可采样的数据，请先加载数据")
        
        return self.data.sample(n=n, random_state=random_state)
