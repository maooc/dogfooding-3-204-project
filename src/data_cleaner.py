import pandas as pd
import numpy as np
from typing import Optional, List, Dict, Any, Union


class DataCleaner:
    def __init__(self, df: Optional[pd.DataFrame] = None):
        self.original_data: Optional[pd.DataFrame] = df.copy() if df is not None else None
        self.cleaned_data: Optional[pd.DataFrame] = df.copy() if df is not None else None
        self.cleaning_report: Dict[str, Any] = {}

    def set_data(self, df: pd.DataFrame) -> None:
        self.original_data = df.copy()
        self.cleaned_data = df.copy()
        self.cleaning_report = {}

    def handle_missing_values(self, strategy: str = 'auto', columns: Optional[List[str]] = None,
                              fill_value: Any = None) -> pd.DataFrame:
        if self.cleaned_data is None:
            raise ValueError("请先设置数据")

        data = self.cleaned_data
        target_columns = columns if columns else data.columns.tolist()
        initial_missing = data[target_columns].isnull().sum().sum()

        for col in target_columns:
            if col not in data.columns:
                continue

            if strategy == 'auto':
                if data[col].dtype in ['int64', 'float64']:
                    col_strategy = 'median'
                else:
                    col_strategy = 'mode'
            else:
                col_strategy = strategy

            if col_strategy == 'drop':
                data = data.dropna(subset=[col])
            elif col_strategy == 'mean':
                data[col] = data[col].fillna(data[col].mean())
            elif col_strategy == 'median':
                data[col] = data[col].fillna(data[col].median())
            elif col_strategy == 'mode':
                mode_val = data[col].mode()[0] if not data[col].mode().empty else fill_value
                data[col] = data[col].fillna(mode_val)
            elif col_strategy == 'ffill':
                data[col] = data[col].fillna(method='ffill')
            elif col_strategy == 'bfill':
                data[col] = data[col].fillna(method='bfill')
            elif col_strategy == 'interpolate':
                data[col] = data[col].interpolate()
            elif col_strategy == 'value':
                data[col] = data[col].fillna(fill_value)

        final_missing = data[target_columns].isnull().sum().sum()
        self.cleaning_report['missing_values'] = {
            'initial_missing': int(initial_missing),
            'final_missing': int(final_missing),
            'handled': int(initial_missing - final_missing),
            'strategy': strategy
        }

        self.cleaned_data = data
        print(f"缺失值处理完成: 处理了 {initial_missing - final_missing} 个缺失值")
        return self.cleaned_data

    def remove_duplicates(self, subset: Optional[List[str]] = None, keep: str = 'first') -> pd.DataFrame:
        if self.cleaned_data is None:
            raise ValueError("请先设置数据")

        initial_count = len(self.cleaned_data)
        self.cleaned_data = self.cleaned_data.drop_duplicates(subset=subset, keep=keep)
        final_count = len(self.cleaned_data)
        removed = initial_count - final_count

        self.cleaning_report['duplicates'] = {
            'initial_rows': initial_count,
            'final_rows': final_count,
            'removed': removed
        }

        print(f"重复值处理完成: 删除了 {removed} 条重复记录")
        return self.cleaned_data

    def convert_data_types(self, type_mapping: Dict[str, str]) -> pd.DataFrame:
        if self.cleaned_data is None:
            raise ValueError("请先设置数据")

        conversion_report = {}
        for col, dtype in type_mapping.items():
            if col not in self.cleaned_data.columns:
                continue
            try:
                if dtype == 'datetime':
                    self.cleaned_data[col] = pd.to_datetime(self.cleaned_data[col])
                else:
                    self.cleaned_data[col] = self.cleaned_data[col].astype(dtype)
                conversion_report[col] = {'success': True, 'new_type': dtype}
            except Exception as e:
                conversion_report[col] = {'success': False, 'error': str(e)}

        self.cleaning_report['type_conversion'] = conversion_report
        print(f"数据类型转换完成")
        return self.cleaned_data

    def detect_outliers(self, column: str, method: str = 'iqr', threshold: float = 1.5) -> pd.Series:
        if self.cleaned_data is None:
            raise ValueError("请先设置数据")

        data = self.cleaned_data[column].dropna()

        if method == 'iqr':
            q1 = data.quantile(0.25)
            q3 = data.quantile(0.75)
            iqr = q3 - q1
            lower_bound = q1 - threshold * iqr
            upper_bound = q3 + threshold * iqr
            outliers = (self.cleaned_data[column] < lower_bound) | (self.cleaned_data[column] > upper_bound)
        elif method == 'zscore':
            z_scores = np.abs((data - data.mean()) / data.std())
            outliers = z_scores > threshold
        else:
            raise ValueError(f"不支持的异常值检测方法: {method}")

        return outliers

    def handle_outliers(self, columns: List[str], method: str = 'cap',
                        detect_method: str = 'iqr', threshold: float = 1.5) -> pd.DataFrame:
        if self.cleaned_data is None:
            raise ValueError("请先设置数据")

        outlier_report = {}
        for col in columns:
            if col not in self.cleaned_data.columns or self.cleaned_data[col].dtype not in ['int64', 'float64']:
                continue

            outliers = self.detect_outliers(col, method=detect_method, threshold=threshold)
            outlier_count = outliers.sum()

            if method == 'remove':
                self.cleaned_data = self.cleaned_data[~outliers]
            elif method == 'cap':
                q1 = self.cleaned_data[col].quantile(0.01)
                q99 = self.cleaned_data[col].quantile(0.99)
                self.cleaned_data[col] = self.cleaned_data[col].clip(q1, q99)
            elif method == 'median':
                median_val = self.cleaned_data[col].median()
                self.cleaned_data.loc[outliers, col] = median_val

            outlier_report[col] = {'detected': int(outlier_count), 'method': method}

        self.cleaning_report['outliers'] = outlier_report
        print(f"异常值处理完成")
        return self.cleaned_data

    def standardize(self, columns: List[str]) -> pd.DataFrame:
        if self.cleaned_data is None:
            raise ValueError("请先设置数据")

        for col in columns:
            if col in self.cleaned_data.columns and self.cleaned_data[col].dtype in ['int64', 'float64']:
                mean = self.cleaned_data[col].mean()
                std = self.cleaned_data[col].std()
                self.cleaned_data[f'{col}_standardized'] = (self.cleaned_data[col] - mean) / std

        print(f"数据标准化完成")
        return self.cleaned_data

    def normalize(self, columns: List[str]) -> pd.DataFrame:
        if self.cleaned_data is None:
            raise ValueError("请先设置数据")

        for col in columns:
            if col in self.cleaned_data.columns and self.cleaned_data[col].dtype in ['int64', 'float64']:
                min_val = self.cleaned_data[col].min()
                max_val = self.cleaned_data[col].max()
                self.cleaned_data[f'{col}_normalized'] = (self.cleaned_data[col] - min_val) / (max_val - min_val)

        print(f"数据归一化完成")
        return self.cleaned_data

    def get_cleaning_report(self) -> Dict[str, Any]:
        return self.cleaning_report

    def get_cleaned_data(self) -> pd.DataFrame:
        if self.cleaned_data is None:
            raise ValueError("请先设置数据并进行清洗")
        return self.cleaned_data.copy()

    def save_cleaned_data(self, output_path: str) -> None:
        if self.cleaned_data is None:
            raise ValueError("请先设置数据并进行清洗")
        
        if output_path.endswith('.csv'):
            self.cleaned_data.to_csv(output_path, index=False, encoding='utf-8-sig')
        elif output_path.endswith('.xlsx'):
            self.cleaned_data.to_excel(output_path, index=False)
        elif output_path.endswith('.json'):
            self.cleaned_data.to_json(output_path, orient='records', force_ascii=False)
        print(f"清洗后的数据已保存至: {output_path}")
