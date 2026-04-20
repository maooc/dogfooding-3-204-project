"""
数据加载模块
支持多种数据格式读取（CSV、Excel、JSON）
"""

import pandas as pd
import json
import os
from pathlib import Path
from typing import Union, Optional, Dict, Any
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class DataLoader:
    """数据加载器类，支持多种格式的数据读取"""
    
    SUPPORTED_FORMATS = ['.csv', '.xlsx', '.xls', '.json']
    
    def __init__(self, file_path: Union[str, Path]):
        """
        初始化数据加载器
        
        Args:
            file_path: 数据文件路径
        """
        self.file_path = Path(file_path)
        self.data: Optional[pd.DataFrame] = None
        self.file_format: Optional[str] = None
        
    def validate_source(self) -> bool:
        """
        验证数据源是否有效
        
        Returns:
            bool: 验证是否通过
        """
        if not self.file_path.exists():
            logger.error(f"文件不存在: {self.file_path}")
            return False
            
        if not self.file_path.is_file():
            logger.error(f"路径不是文件: {self.file_path}")
            return False
            
        self.file_format = self.file_path.suffix.lower()
        if self.file_format not in self.SUPPORTED_FORMATS:
            logger.error(f"不支持的文件格式: {self.file_format}")
            logger.info(f"支持的格式: {', '.join(self.SUPPORTED_FORMATS)}")
            return False
            
        logger.info(f"数据源验证通过: {self.file_path}")
        return True
    
    def load(self, **kwargs) -> pd.DataFrame:
        """
        加载数据文件
        
        Args:
            **kwargs: 传递给具体读取函数的额外参数
            
        Returns:
            pd.DataFrame: 加载的数据
            
        Raises:
            ValueError: 数据源验证失败
            Exception: 读取数据时发生错误
        """
        if not self.validate_source():
            raise ValueError("数据源验证失败")
        
        try:
            logger.info(f"开始加载数据: {self.file_path}")
            
            if self.file_format == '.csv':
                self.data = self._load_csv(**kwargs)
            elif self.file_format in ['.xlsx', '.xls']:
                self.data = self._load_excel(**kwargs)
            elif self.file_format == '.json':
                self.data = self._load_json(**kwargs)
            
            logger.info(f"数据加载成功，共 {len(self.data)} 行，{len(self.data.columns)} 列")
            return self.data
            
        except Exception as e:
            logger.error(f"数据加载失败: {str(e)}")
            raise
    
    def _load_csv(self, **kwargs) -> pd.DataFrame:
        """加载CSV文件"""
        default_params = {
            'encoding': 'utf-8',
            'parse_dates': True,
            'low_memory': False
        }
        default_params.update(kwargs)
        return pd.read_csv(self.file_path, **default_params)
    
    def _load_excel(self, **kwargs) -> pd.DataFrame:
        """加载Excel文件"""
        default_params = {
            'engine': 'openpyxl'
        }
        default_params.update(kwargs)
        return pd.read_excel(self.file_path, **default_params)
    
    def _load_json(self, **kwargs) -> pd.DataFrame:
        """加载JSON文件"""
        default_params = {
            'orient': 'records'
        }
        default_params.update(kwargs)
        return pd.read_json(self.file_path, **default_params)
    
    def show_info(self) -> None:
        """展示数据基本信息"""
        if self.data is None:
            logger.warning("请先加载数据")
            return
        
        print("\n" + "=" * 60)
        print("数据基本信息")
        print("=" * 60)
        
        print(f"\n数据形状: {self.data.shape[0]} 行 × {self.data.shape[1]} 列")
        print(f"\n列名: {list(self.data.columns)}")
        
        print("\n数据类型:")
        print(self.data.dtypes)
        
        print("\n缺失值统计:")
        missing = self.data.isnull().sum()
        missing_pct = (missing / len(self.data) * 100).round(2)
        missing_df = pd.DataFrame({
            '缺失数量': missing,
            '缺失比例(%)': missing_pct
        })
        print(missing_df[missing_df['缺失数量'] > 0] if missing.sum() > 0 else "无缺失值")
        
        print("\n重复行数量:", self.data.duplicated().sum())
        
        print("\n内存使用: {:.2f} MB".format(self.data.memory_usage(deep=True).sum() / 1024**2))
        
        print("\n前5行数据预览:")
        print(self.data.head())
        
        print("\n后5行数据预览:")
        print(self.data.tail())
        
        print("\n描述性统计:")
        print(self.data.describe())
        
        print("=" * 60 + "\n")
    
    def get_summary(self) -> Dict[str, Any]:
        """
        获取数据摘要信息
        
        Returns:
            Dict: 包含数据基本信息的字典
        """
        if self.data is None:
            return {}
        
        return {
            'file_path': str(self.file_path),
            'rows': len(self.data),
            'columns': len(self.data.columns),
            'column_names': list(self.data.columns),
            'dtypes': self.data.dtypes.to_dict(),
            'missing_values': self.data.isnull().sum().to_dict(),
            'missing_percentage': (self.data.isnull().sum() / len(self.data) * 100).round(2).to_dict(),
            'duplicate_rows': self.data.duplicated().sum(),
            'memory_usage_mb': round(self.data.memory_usage(deep=True).sum() / 1024**2, 2)
        }


def load_data(file_path: Union[str, Path], **kwargs) -> pd.DataFrame:
    """
    便捷函数：快速加载数据
    
    Args:
        file_path: 数据文件路径
        **kwargs: 额外参数
        
    Returns:
        pd.DataFrame: 加载的数据
    """
    loader = DataLoader(file_path)
    return loader.load(**kwargs)


if __name__ == "__main__":
    # 测试代码
    print("数据加载模块测试")
    print("=" * 60)
    
    # 创建测试数据
    test_data = pd.DataFrame({
        '订单ID': range(1, 101),
        '用户ID': [f'U{str(i).zfill(4)}' for i in range(1, 101)],
        '产品类别': ['电子产品', '服装', '食品', '家居'] * 25,
        '销售金额': [100 + i * 10 for i in range(100)],
        '购买时间': pd.date_range('2023-01-01', periods=100, freq='D'),
        '地区': ['北京', '上海', '广州', '深圳'] * 25
    })
    
    # 保存测试数据
    test_dir = Path(__file__).parent / 'data'
    test_dir.mkdir(exist_ok=True)
    
    # 测试CSV
    csv_path = test_dir / 'test_data.csv'
    test_data.to_csv(csv_path, index=False, encoding='utf-8-sig')
    
    loader = DataLoader(csv_path)
    df = loader.load()
    loader.show_info()
    
    print("\n数据加载模块测试完成！")
