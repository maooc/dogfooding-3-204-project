import pandas as pd
import numpy as np
from typing import Optional, Union, List, Dict
import warnings

warnings.filterwarnings('ignore')

class DataCleaner:
    def __init__(self, df: Optional[pd.DataFrame] = None):
        self.original_df = df.copy() if df is not None else None
        self.df = df.copy() if df is not None else None
        self.cleaning_log = []
        
    def set_data(self, df: pd.DataFrame) -> None:
        self.original_df = df.copy()
        self.df = df.copy()
        self.cleaning_log = []
        
    def get_data(self) -> Optional[pd.DataFrame]:
        return self.df
    
    def get_cleaning_report(self) -> List[str]:
        return self.cleaning_log
    
    def handle_missing_values(self, 
                              method: str = 'drop',
                              columns: Optional[List[str]] = None,
                              fill_value: Optional[Union[str, int, float]] = None,
                              interpolation_method: Optional[str] = None) -> pd.DataFrame:
        if self.df is None:
            raise ValueError("没有数据可处理，请先设置数据")
        
        if columns is None:
            columns = self.df.columns.tolist()
        
        initial_missing = self.df[columns].isnull().sum().sum()
        
        if method == 'drop':
            rows_before = len(self.df)
            self.df = self.df.dropna(subset=columns)
            rows_after = len(self.df)
            self.cleaning_log.append(
                f"删除缺失值: 删除 {rows_before - rows_after} 行 (缺失值: {initial_missing})"
            )
            
        elif method == 'fill':
            if fill_value is None:
                raise ValueError("填充方法需要指定 fill_value")
            self.df[columns] = self.df[columns].fillna(fill_value)
            self.cleaning_log.append(
                f"填充缺失值: 用 '{fill_value}' 填充 {initial_missing} 个缺失值"
            )
            
        elif method == 'mean':
            numeric_cols = [col for col in columns if pd.api.types.is_numeric_dtype(self.df[col])]
            for col in numeric_cols:
                mean_val = self.df[col].mean()
                self.df[col] = self.df[col].fillna(mean_val)
            self.cleaning_log.append(
                f"均值填充: 对 {len(numeric_cols)} 个数值列用均值填充缺失值"
            )
            
        elif method == 'median':
            numeric_cols = [col for col in columns if pd.api.types.is_numeric_dtype(self.df[col])]
            for col in numeric_cols:
                median_val = self.df[col].median()
                self.df[col] = self.df[col].fillna(median_val)
            self.cleaning_log.append(
                f"中位数填充: 对 {len(numeric_cols)} 个数值列用中位数填充缺失值"
            )
            
        elif method == 'mode':
            for col in columns:
                if col in self.df.columns:
                    mode_val = self.df[col].mode()
                    if not mode_val.empty:
                        self.df[col] = self.df[col].fillna(mode_val.iloc[0])
            self.cleaning_log.append(
                f"众数填充: 对指定列用众数填充缺失值"
            )
            
        elif method == 'interpolate':
            if interpolation_method is None:
                interpolation_method = 'linear'
            numeric_cols = [col for col in columns if pd.api.types.is_numeric_dtype(self.df[col])]
            for col in numeric_cols:
                self.df[col] = self.df[col].interpolate(method=interpolation_method)
            self.cleaning_log.append(
                f"插值填充: 对 {len(numeric_cols)} 个数值列使用 {interpolation_method} 插值"
            )
            
        elif method == 'forward_fill':
            self.df[columns] = self.df[columns].fillna(method='ffill')
            self.cleaning_log.append(
                f"前向填充: 对指定列使用前向填充"
            )
            
        elif method == 'backward_fill':
            self.df[columns] = self.df[columns].fillna(method='bfill')
            self.cleaning_log.append(
                f"后向填充: 对指定列使用后向填充"
            )
        
        else:
            raise ValueError(f"不支持的缺失值处理方法: {method}")
        
        return self.df
    
    def handle_duplicates(self, 
                          subset: Optional[List[str]] = None,
                          keep: str = 'first',
                          method: str = 'drop') -> pd.DataFrame:
        if self.df is None:
            raise ValueError("没有数据可处理，请先设置数据")
        
        duplicates_before = self.df.duplicated(subset=subset, keep=False).sum()
        
        if method == 'drop':
            self.df = self.df.drop_duplicates(subset=subset, keep=keep)
            self.cleaning_log.append(
                f"删除重复值: 删除 {duplicates_before} 条重复记录 (保留策略: {keep})"
            )
        elif method == 'mark':
            self.df['is_duplicate'] = self.df.duplicated(subset=subset, keep=keep)
            self.cleaning_log.append(
                f"标记重复值: 标记 {duplicates_before} 条重复记录"
            )
        
        return self.df
    
    def convert_data_types(self, 
                           column: str, 
                           target_type: str,
                           date_format: Optional[str] = None) -> pd.DataFrame:
        if self.df is None:
            raise ValueError("没有数据可处理，请先设置数据")
        
        if column not in self.df.columns:
            raise ValueError(f"列 '{column}' 不存在")
        
        original_type = str(self.df[column].dtype)
        
        try:
            if target_type == 'int':
                self.df[column] = pd.to_numeric(self.df[column], errors='coerce').astype('Int64')
            elif target_type == 'float':
                self.df[column] = pd.to_numeric(self.df[column], errors='coerce')
            elif target_type == 'str':
                self.df[column] = self.df[column].astype(str)
            elif target_type == 'datetime':
                if date_format:
                    self.df[column] = pd.to_datetime(self.df[column], format=date_format, errors='coerce')
                else:
                    self.df[column] = pd.to_datetime(self.df[column], errors='coerce')
            elif target_type == 'category':
                self.df[column] = self.df[column].astype('category')
            elif target_type == 'bool':
                self.df[column] = self.df[column].astype(bool)
            else:
                raise ValueError(f"不支持的目标类型: {target_type}")
            
            self.cleaning_log.append(
                f"类型转换: 列 '{column}' 从 {original_type} 转换为 {target_type}"
            )
            
        except Exception as e:
            self.cleaning_log.append(
                f"类型转换失败: 列 '{column}' - {str(e)}"
            )
            raise
        
        return self.df
    
    def detect_outliers(self, 
                        column: str,
                        method: str = 'iqr',
                        threshold: Optional[float] = None) -> Dict:
        if self.df is None:
            raise ValueError("没有数据可处理，请先设置数据")
        
        if column not in self.df.columns:
            raise ValueError(f"列 '{column}' 不存在")
        
        if not pd.api.types.is_numeric_dtype(self.df[column]):
            raise ValueError(f"列 '{column}' 不是数值类型")
        
        data = self.df[column].dropna()
        outliers_info = {'method': method, 'outliers_count': 0, 'outliers_indices': []}
        
        if method == 'iqr':
            Q1 = data.quantile(0.25)
            Q3 = data.quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outliers_mask = (data < lower_bound) | (data > upper_bound)
            outliers_info['lower_bound'] = lower_bound
            outliers_info['upper_bound'] = upper_bound
            outliers_info['outliers_count'] = outliers_mask.sum()
            outliers_info['outliers_indices'] = data[outliers_mask].index.tolist()
            outliers_info['outliers_percentage'] = (outliers_mask.sum() / len(data)) * 100
            
        elif method == 'zscore':
            if threshold is None:
                threshold = 3.0
            
            mean = data.mean()
            std = data.std()
            z_scores = np.abs((data - mean) / std)
            
            outliers_mask = z_scores > threshold
            outliers_info['threshold'] = threshold
            outliers_info['outliers_count'] = outliers_mask.sum()
            outliers_info['outliers_indices'] = data[outliers_mask].index.tolist()
            outliers_info['outliers_percentage'] = (outliers_mask.sum() / len(data)) * 100
            
        elif method == 'percentile':
            if threshold is None:
                lower_percentile = 1
                upper_percentile = 99
            else:
                lower_percentile = threshold
                upper_percentile = 100 - threshold
            
            lower_bound = data.quantile(lower_percentile / 100)
            upper_bound = data.quantile(upper_percentile / 100)
            
            outliers_mask = (data < lower_bound) | (data > upper_bound)
            outliers_info['lower_percentile'] = lower_percentile
            outliers_info['upper_percentile'] = upper_percentile
            outliers_info['lower_bound'] = lower_bound
            outliers_info['upper_bound'] = upper_bound
            outliers_info['outliers_count'] = outliers_mask.sum()
            outliers_info['outliers_indices'] = data[outliers_mask].index.tolist()
            outliers_info['outliers_percentage'] = (outliers_mask.sum() / len(data)) * 100
        
        return outliers_info
    
    def handle_outliers(self,
                        column: str,
                        method: str = 'iqr',
                        action: str = 'remove',
                        threshold: Optional[float] = None,
                        replacement: Optional[float] = None) -> pd.DataFrame:
        if self.df is None:
            raise ValueError("没有数据可处理，请先设置数据")
        
        outliers_info = self.detect_outliers(column, method, threshold)
        outliers_indices = outliers_info['outliers_indices']
        
        if action == 'remove':
            self.df = self.df.drop(index=outliers_indices)
            self.cleaning_log.append(
                f"删除异常值: 从列 '{column}' 删除 {len(outliers_indices)} 条异常记录"
            )
            
        elif action == 'replace':
            if replacement is None:
                if method == 'iqr':
                    replacement = self.df[column].median()
                else:
                    replacement = self.df[column].mean()
            
            self.df.loc[outliers_indices, column] = replacement
            self.cleaning_log.append(
                f"替换异常值: 将列 '{column}' 的 {len(outliers_indices)} 个异常值替换为 {replacement:.2f}"
            )
            
        elif action == 'cap':
            if method == 'iqr':
                lower_bound = outliers_info['lower_bound']
                upper_bound = outliers_info['upper_bound']
            else:
                Q1 = self.df[column].quantile(0.25)
                Q3 = self.df[column].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
            
            self.df[column] = self.df[column].clip(lower=lower_bound, upper=upper_bound)
            self.cleaning_log.append(
                f"截断异常值: 将列 '{column}' 的值限制在 [{lower_bound:.2f}, {upper_bound:.2f}] 范围内"
            )
            
        elif action == 'mark':
            self.df[f'{column}_is_outlier'] = False
            self.df.loc[outliers_indices, f'{column}_is_outlier'] = True
            self.cleaning_log.append(
                f"标记异常值: 在列 '{column}' 标记 {len(outliers_indices)} 个异常值"
            )
        
        return self.df
    
    def normalize_data(self,
                       columns: Optional[List[str]] = None,
                       method: str = 'minmax') -> pd.DataFrame:
        if self.df is None:
            raise ValueError("没有数据可处理，请先设置数据")
        
        if columns is None:
            columns = self.df.select_dtypes(include=[np.number]).columns.tolist()
        
        for col in columns:
            if not pd.api.types.is_numeric_dtype(self.df[col]):
                continue
            
            if method == 'minmax':
                min_val = self.df[col].min()
                max_val = self.df[col].max()
                if max_val != min_val:
                    self.df[f'{col}_normalized'] = (self.df[col] - min_val) / (max_val - min_val)
                else:
                    self.df[f'{col}_normalized'] = 0
                    
            elif method == 'zscore':
                mean_val = self.df[col].mean()
                std_val = self.df[col].std()
                if std_val != 0:
                    self.df[f'{col}_standardized'] = (self.df[col] - mean_val) / std_val
                else:
                    self.df[f'{col}_standardized'] = 0
                    
            elif method == 'robust':
                median_val = self.df[col].median()
                iqr_val = self.df[col].quantile(0.75) - self.df[col].quantile(0.25)
                if iqr_val != 0:
                    self.df[f'{col}_robust_scaled'] = (self.df[col] - median_val) / iqr_val
                else:
                    self.df[f'{col}_robust_scaled'] = 0
        
        self.cleaning_log.append(
            f"数据标准化: 对 {len(columns)} 个列使用 {method} 方法进行标准化"
        )
        
        return self.df
    
    def clean_text_data(self,
                        column: str,
                        operations: List[str] = None) -> pd.DataFrame:
        if self.df is None:
            raise ValueError("没有数据可处理，请先设置数据")
        
        if operations is None:
            operations = ['strip', 'lower']
        
        if column not in self.df.columns:
            raise ValueError(f"列 '{column}' 不存在")
        
        for op in operations:
            if op == 'strip':
                self.df[column] = self.df[column].astype(str).str.strip()
            elif op == 'lower':
                self.df[column] = self.df[column].astype(str).str.lower()
            elif op == 'upper':
                self.df[column] = self.df[column].astype(str).str.upper()
            elif op == 'remove_spaces':
                self.df[column] = self.df[column].astype(str).str.replace(r'\s+', '', regex=True)
            elif op == 'remove_special_chars':
                self.df[column] = self.df[column].astype(str).str.replace(r'[^\w\s]', '', regex=True)
        
        self.cleaning_log.append(
            f"文本清洗: 对列 '{column}' 执行 {operations} 操作"
        )
        
        return self.df
    
    def reset_to_original(self) -> pd.DataFrame:
        if self.original_df is None:
            raise ValueError("没有原始数据可恢复")
        
        self.df = self.original_df.copy()
        self.cleaning_log.append("重置数据: 恢复到原始数据")
        
        return self.df
    
    def get_cleaning_summary(self) -> Dict:
        if self.df is None or self.original_df is None:
            return {'error': '没有数据可比较'}
        
        summary = {
            'original_rows': len(self.original_df),
            'current_rows': len(self.df),
            'rows_removed': len(self.original_df) - len(self.df),
            'original_missing': self.original_df.isnull().sum().sum(),
            'current_missing': self.df.isnull().sum().sum(),
            'missing_handled': self.original_df.isnull().sum().sum() - self.df.isnull().sum().sum(),
            'operations_performed': len(self.cleaning_log),
            'cleaning_log': self.cleaning_log
        }
        
        return summary
    
    def display_cleaning_summary(self) -> None:
        summary = self.get_cleaning_summary()
        
        print("=" * 60)
        print("数据清洗摘要")
        print("=" * 60)
        print(f"\n原始数据行数: {summary['original_rows']}")
        print(f"当前数据行数: {summary['current_rows']}")
        print(f"删除行数: {summary['rows_removed']}")
        print(f"\n原始缺失值: {summary['original_missing']}")
        print(f"当前缺失值: {summary['current_missing']}")
        print(f"处理缺失值: {summary['missing_handled']}")
        print(f"\n执行操作数: {summary['operations_performed']}")
        
        if summary['cleaning_log']:
            print("\n清洗日志:")
            for i, log in enumerate(summary['cleaning_log'], 1):
                print(f"  {i}. {log}")
        
        print("=" * 60)
