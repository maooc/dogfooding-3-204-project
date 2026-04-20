import pandas as pd
import os
from typing import Optional, Dict, Any


class DataLoader:
    def __init__(self):
        self.data: Optional[pd.DataFrame] = None
        self.file_path: Optional[str] = None
        self.file_type: Optional[str] = None

    def load_data(self, file_path: str, **kwargs) -> pd.DataFrame:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")

        self.file_path = file_path
        self.file_type = self._detect_file_type(file_path)

        try:
            if self.file_type == 'csv':
                self.data = pd.read_csv(file_path, **kwargs)
            elif self.file_type == 'excel':
                self.data = pd.read_excel(file_path, **kwargs)
            elif self.file_type == 'json':
                self.data = pd.read_json(file_path, **kwargs)
            else:
                raise ValueError(f"不支持的文件格式: {self.file_type}")

            print(f"数据加载成功! 文件: {file_path}")
            return self.data

        except Exception as e:
            raise RuntimeError(f"加载数据失败: {str(e)}")

    def _detect_file_type(self, file_path: str) -> str:
        ext = os.path.splitext(file_path)[1].lower()
        type_mapping = {
            '.csv': 'csv',
            '.xlsx': 'excel',
            '.xls': 'excel',
            '.json': 'json'
        }
        return type_mapping.get(ext, 'unknown')

    def validate_data(self, required_columns: Optional[list] = None) -> Dict[str, Any]:
        if self.data is None:
            raise ValueError("没有加载数据，请先调用 load_data()")

        validation_report = {
            'total_rows': len(self.data),
            'total_columns': len(self.data.columns),
            'columns': list(self.data.columns),
            'missing_values': self.data.isnull().sum().to_dict(),
            'missing_percentage': (self.data.isnull().sum() / len(self.data) * 100).round(2).to_dict(),
            'duplicate_rows': self.data.duplicated().sum(),
            'data_types': self.data.dtypes.astype(str).to_dict(),
            'required_columns_check': None
        }

        if required_columns:
            missing_cols = [col for col in required_columns if col not in self.data.columns]
            validation_report['required_columns_check'] = {
                'missing_columns': missing_cols,
                'all_present': len(missing_cols) == 0
            }

        return validation_report

    def show_basic_info(self) -> None:
        if self.data is None:
            raise ValueError("没有加载数据，请先调用 load_data()")

        print("=" * 60)
        print("数据基本信息")
        print("=" * 60)
        print(f"数据行数: {len(self.data)}")
        print(f"数据列数: {len(self.data.columns)}")
        print(f"\n列名列表:")
        for i, col in enumerate(self.data.columns, 1):
            print(f"  {i}. {col} ({self.data[col].dtype})")

        print(f"\n缺失值统计:")
        missing = self.data.isnull().sum()
        missing = missing[missing > 0]
        if len(missing) > 0:
            for col, count in missing.items():
                print(f"  {col}: {count} ({count/len(self.data)*100:.2f}%)")
        else:
            print("  无缺失值")

        print(f"\n重复行数: {self.data.duplicated().sum()}")
        print("=" * 60)

    def show_sample(self, n: int = 5) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("没有加载数据，请先调用 load_data()")
        return self.data.head(n)

    def get_data(self) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("没有加载数据，请先调用 load_data()")
        return self.data.copy()
