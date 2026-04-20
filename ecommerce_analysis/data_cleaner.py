"""
数据清洗模块
处理缺失值、重复值、异常值，以及数据类型转换和标准化
"""

import pandas as pd
import numpy as np
from typing import Union, List, Dict, Optional, Callable, Any
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def _zscore(data):
    """
    使用NumPy实现Z-score标准化
    替代scipy.stats.zscore
    """
    data = np.array(data)
    mean = np.mean(data)
    std = np.std(data, ddof=0)
    if std == 0:
        return np.zeros_like(data)
    return (data - mean) / std

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class DataCleaner:
    """数据清洗器类"""
    
    def __init__(self, data: pd.DataFrame):
        """
        初始化数据清洗器
        
        Args:
            data: 待清洗的数据框
        """
        self.original_data = data.copy()
        self.data = data.copy()
        self.cleaning_log: List[Dict[str, Any]] = []
        
    def get_data(self) -> pd.DataFrame:
        """获取清洗后的数据"""
        return self.data.copy()
    
    def reset(self) -> 'DataCleaner':
        """重置数据到原始状态"""
        self.data = self.original_data.copy()
        self.cleaning_log.append({'operation': 'reset', 'details': '数据重置为原始状态'})
        logger.info("数据已重置为原始状态")
        return self
    
    def log_operation(self, operation: str, details: str, affected_rows: int = 0) -> None:
        """记录清洗操作"""
        self.cleaning_log.append({
            'operation': operation,
            'details': details,
            'affected_rows': affected_rows,
            'remaining_rows': len(self.data)
        })
        logger.info(f"{operation}: {details}")
    
    # ==================== 缺失值处理 ====================
    
    def handle_missing(self, 
                       strategy: str = 'drop',
                       columns: Optional[List[str]] = None,
                       fill_value: Any = None,
                       method: str = 'mean') -> 'DataCleaner':
        """
        处理缺失值
        
        Args:
            strategy: 处理策略 ('drop', 'fill', 'interpolate', 'ffill', 'bfill')
            columns: 指定处理的列，None表示所有列
            fill_value: 填充值（当strategy='fill'时使用）
            method: 填充方法 ('mean', 'median', 'mode', 'constant')
            
        Returns:
            DataCleaner: 支持链式调用
        """
        target_cols = columns if columns else self.data.columns.tolist()
        original_count = len(self.data)
        
        if strategy == 'drop':
            # 删除包含缺失值的行
            self.data = self.data.dropna(subset=target_cols)
            dropped_count = original_count - len(self.data)
            self.log_operation('handle_missing', f'删除缺失值行: {dropped_count} 行被删除', dropped_count)
            
        elif strategy == 'fill':
            for col in target_cols:
                if self.data[col].isnull().sum() > 0:
                    if method == 'mean' and pd.api.types.is_numeric_dtype(self.data[col]):
                        fill_val = self.data[col].mean()
                    elif method == 'median' and pd.api.types.is_numeric_dtype(self.data[col]):
                        fill_val = self.data[col].median()
                    elif method == 'mode':
                        fill_val = self.data[col].mode()[0] if not self.data[col].mode().empty else None
                    elif method == 'constant':
                        fill_val = fill_value
                    else:
                        continue
                    
                    missing_count = self.data[col].isnull().sum()
                    self.data[col].fillna(fill_val, inplace=True)
                    self.log_operation('handle_missing', 
                                     f'列 {col} 使用 {method}={fill_val} 填充 {missing_count} 个缺失值')
                    
        elif strategy == 'interpolate':
            for col in target_cols:
                if pd.api.types.is_numeric_dtype(self.data[col]):
                    missing_count = self.data[col].isnull().sum()
                    if missing_count > 0:
                        self.data[col].interpolate(method='linear', inplace=True)
                        self.log_operation('handle_missing', 
                                         f'列 {col} 使用线性插值填充 {missing_count} 个缺失值')
                        
        elif strategy == 'ffill':
            self.data[target_cols] = self.data[target_cols].fillna(method='ffill')
            self.log_operation('handle_missing', '使用前向填充处理缺失值')
            
        elif strategy == 'bfill':
            self.data[target_cols] = self.data[target_cols].fillna(method='bfill')
            self.log_operation('handle_missing', '使用后向填充处理缺失值')
        
        return self
    
    # ==================== 重复值处理 ====================
    
    def remove_duplicates(self, 
                          subset: Optional[List[str]] = None,
                          keep: str = 'first') -> 'DataCleaner':
        """
        删除重复值
        
        Args:
            subset: 指定检查重复的列，None表示所有列
            keep: 保留哪个重复项 ('first', 'last', False)
            
        Returns:
            DataCleaner: 支持链式调用
        """
        original_count = len(self.data)
        self.data = self.data.drop_duplicates(subset=subset, keep=keep)
        removed_count = original_count - len(self.data)
        
        self.log_operation('remove_duplicates', 
                          f'删除 {removed_count} 个重复行',
                          removed_count)
        return self
    
    def find_duplicates(self, subset: Optional[List[str]] = None) -> pd.DataFrame:
        """
        查找重复行
        
        Args:
            subset: 指定检查重复的列
            
        Returns:
            pd.DataFrame: 重复的行
        """
        return self.data[self.data.duplicated(subset=subset, keep=False)]
    
    # ==================== 数据类型转换 ====================
    
    def convert_types(self, type_mapping: Dict[str, str]) -> 'DataCleaner':
        """
        转换数据类型
        
        Args:
            type_mapping: 列名到类型的映射字典，如 {'col1': 'int64', 'col2': 'datetime64'}
            
        Returns:
            DataCleaner: 支持链式调用
        """
        for col, dtype in type_mapping.items():
            if col in self.data.columns:
                try:
                    if dtype == 'datetime64':
                        self.data[col] = pd.to_datetime(self.data[col])
                    elif dtype == 'category':
                        self.data[col] = self.data[col].astype('category')
                    else:
                        self.data[col] = self.data[col].astype(dtype)
                    self.log_operation('convert_types', f'列 {col} 转换为 {dtype}')
                except Exception as e:
                    logger.warning(f'转换列 {col} 到 {dtype} 失败: {str(e)}')
        return self
    
    def auto_convert_types(self) -> 'DataCleaner':
        """
        自动转换数据类型（智能推断）
        
        Returns:
            DataCleaner: 支持链式调用
        """
        for col in self.data.columns:
            # 尝试转换为数值类型
            if self.data[col].dtype == 'object':
                try:
                    converted = pd.to_numeric(self.data[col], errors='coerce')
                    if converted.notna().sum() / len(converted) > 0.8:  # 80%以上可以转换
                        self.data[col] = converted
                        self.log_operation('auto_convert_types', f'列 {col} 自动转换为数值类型')
                        continue
                except:
                    pass
                
                # 尝试转换为日期类型
                try:
                    if any(keyword in col.lower() for keyword in ['time', 'date', '时间', '日期']):
                        self.data[col] = pd.to_datetime(self.data[col])
                        self.log_operation('auto_convert_types', f'列 {col} 自动转换为日期类型')
                        continue
                except:
                    pass
        
        return self
    
    # ==================== 异常值处理 ====================
    
    def detect_outliers(self, 
                        columns: List[str],
                        method: str = 'iqr',
                        threshold: float = 1.5) -> Dict[str, pd.DataFrame]:
        """
        检测异常值
        
        Args:
            columns: 要检测的数值列
            method: 检测方法 ('iqr', 'zscore', 'mad')
            threshold: 阈值
            
        Returns:
            Dict: 各列的异常值信息
        """
        outliers_info = {}
        
        for col in columns:
            if not pd.api.types.is_numeric_dtype(self.data[col]):
                continue
                
            if method == 'iqr':
                Q1 = self.data[col].quantile(0.25)
                Q3 = self.data[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - threshold * IQR
                upper_bound = Q3 + threshold * IQR
                mask = (self.data[col] < lower_bound) | (self.data[col] > upper_bound)
                
            elif method == 'zscore':
                col_data = self.data[col].dropna()
                z_scores = np.abs(_zscore(col_data))
                mask = pd.Series(np.abs(z_scores) > threshold, index=col_data.index).reindex(self.data.index, fill_value=False)
                
            elif method == 'mad':
                median = self.data[col].median()
                mad = np.median(np.abs(self.data[col] - median))
                modified_z = 0.6745 * (self.data[col] - median) / mad
                mask = np.abs(modified_z) > threshold
            
            outliers = self.data[mask]
            outliers_info[col] = {
                'outliers': outliers,
                'count': len(outliers),
                'percentage': len(outliers) / len(self.data) * 100,
                'bounds': (lower_bound, upper_bound) if method == 'iqr' else None
            }
        
        return outliers_info
    
    def handle_outliers(self,
                        columns: List[str],
                        method: str = 'iqr',
                        action: str = 'clip',
                        threshold: float = 1.5) -> 'DataCleaner':
        """
        处理异常值
        
        Args:
            columns: 要处理的列
            method: 检测方法
            action: 处理方式 ('clip', 'remove', 'nan')
            threshold: 阈值
            
        Returns:
            DataCleaner: 支持链式调用
        """
        outliers_info = self.detect_outliers(columns, method, threshold)
        
        for col, info in outliers_info.items():
            if info['count'] == 0:
                continue
            
            if method == 'iqr' and info['bounds']:
                lower_bound, upper_bound = info['bounds']
                
                if action == 'clip':
                    # 截断处理
                    self.data[col] = self.data[col].clip(lower=lower_bound, upper=upper_bound)
                    self.log_operation('handle_outliers', 
                                     f'列 {col} 截断 {info["count"]} 个异常值到 [{lower_bound:.2f}, {upper_bound:.2f}]')
                    
                elif action == 'remove':
                    # 删除异常行
                    mask = (self.data[col] >= lower_bound) & (self.data[col] <= upper_bound)
                    self.data = self.data[mask]
                    self.log_operation('handle_outliers', 
                                     f'删除 {info["count"]} 个异常值行', 
                                     info['count'])
                    
                elif action == 'nan':
                    # 设为缺失值
                    mask = (self.data[col] < lower_bound) | (self.data[col] > upper_bound)
                    self.data.loc[mask, col] = np.nan
                    self.log_operation('handle_outliers', 
                                     f'列 {col} 将 {info["count"]} 个异常值设为缺失值')
        
        return self
    
    # ==================== 数据标准化和归一化 ====================
    
    def normalize(self, 
                  columns: List[str],
                  method: str = 'minmax') -> 'DataCleaner':
        """
        数据标准化/归一化
        
        Args:
            columns: 要处理的列
            method: 方法 ('minmax', 'zscore', 'robust', 'maxabs')
            
        Returns:
            DataCleaner: 支持链式调用
        """
        for col in columns:
            if not pd.api.types.is_numeric_dtype(self.data[col]):
                logger.warning(f'列 {col} 不是数值类型，跳过归一化')
                continue
            
            col_data = self.data[col]
            
            if method == 'minmax':
                # 最小-最大归一化 [0, 1]
                min_val = col_data.min()
                max_val = col_data.max()
                if max_val > min_val:
                    self.data[col] = (col_data - min_val) / (max_val - min_val)
                    
            elif method == 'zscore':
                # Z-score标准化
                mean = col_data.mean()
                std = col_data.std()
                if std > 0:
                    self.data[col] = (col_data - mean) / std
                    
            elif method == 'robust':
                # Robust标准化（使用中位数和IQR）
                median = col_data.median()
                q75 = col_data.quantile(0.75)
                q25 = col_data.quantile(0.25)
                iqr = q75 - q25
                if iqr > 0:
                    self.data[col] = (col_data - median) / iqr
                    
            elif method == 'maxabs':
                # 最大绝对值归一化 [-1, 1]
                max_abs = col_data.abs().max()
                if max_abs > 0:
                    self.data[col] = col_data / max_abs
            
            self.log_operation('normalize', f'列 {col} 使用 {method} 方法归一化')
        
        return self
    
    # ==================== 文本清洗 ====================
    
    def clean_text(self, 
                   columns: List[str],
                   lowercase: bool = False,
                   remove_spaces: bool = False,
                   remove_special_chars: bool = False) -> 'DataCleaner':
        """
        清洗文本数据
        
        Args:
            columns: 要处理的列
            lowercase: 是否转小写
            remove_spaces: 是否移除空格
            remove_special_chars: 是否移除特殊字符
            
        Returns:
            DataCleaner: 支持链式调用
        """
        import re
        
        for col in columns:
            if self.data[col].dtype != 'object':
                continue
            
            if lowercase:
                self.data[col] = self.data[col].str.lower()
            
            if remove_spaces:
                self.data[col] = self.data[col].str.replace(' ', '', regex=False)
            
            if remove_special_chars:
                self.data[col] = self.data[col].apply(
                    lambda x: re.sub(r'[^\w\s]', '', str(x)) if pd.notna(x) else x
                )
        
        self.log_operation('clean_text', f'清洗列 {columns} 的文本数据')
        return self
    
    def get_cleaning_report(self) -> pd.DataFrame:
        """获取清洗报告"""
        return pd.DataFrame(self.cleaning_log)


if __name__ == "__main__":
    # 测试代码
    print("数据清洗模块测试")
    print("=" * 60)
    
    # 创建测试数据
    np.random.seed(42)
    test_data = pd.DataFrame({
        'A': [1, 2, np.nan, 4, 5, 5, 100],
        'B': ['a', 'b', 'c', 'd', 'e', 'e', 'f'],
        'C': [10, 20, 30, np.nan, 50, 50, 200]
    })
    
    print("原始数据:")
    print(test_data)
    print(f"\n缺失值:\n{test_data.isnull().sum()}")
    print(f"\n重复行: {test_data.duplicated().sum()}")
    
    # 测试清洗流程
    cleaner = DataCleaner(test_data)
    cleaner.handle_missing(strategy='fill', method='mean')\
           .remove_duplicates()\
           .handle_outliers(columns=['A', 'C'], method='iqr', action='clip')\
           .normalize(columns=['A', 'C'], method='minmax')
    
    print("\n清洗后的数据:")
    print(cleaner.get_data())
    
    print("\n清洗日志:")
    print(cleaner.get_cleaning_report())
    
    print("\n数据清洗模块测试完成！")
