import pandas as pd
import numpy as np
from typing import Optional, Union, List, Dict, Tuple
from datetime import datetime
import warnings

warnings.filterwarnings('ignore')

class DataAnalyzer:
    def __init__(self, df: Optional[pd.DataFrame] = None):
        self.df = df
        
    def set_data(self, df: pd.DataFrame) -> None:
        self.df = df
        
    def get_data(self) -> Optional[pd.DataFrame]:
        return self.df
    
    def descriptive_statistics(self, 
                               columns: Optional[List[str]] = None) -> pd.DataFrame:
        if self.df is None:
            raise ValueError("没有数据可分析，请先设置数据")
        
        if columns is None:
            numeric_df = self.df.select_dtypes(include=[np.number])
        else:
            numeric_df = self.df[columns]
        
        stats = numeric_df.describe().T
        stats['variance'] = numeric_df.var()
        stats['skewness'] = numeric_df.skew()
        stats['kurtosis'] = numeric_df.kurtosis()
        stats['median'] = numeric_df.median()
        stats['mode'] = numeric_df.mode().iloc[0] if not numeric_df.mode().empty else np.nan
        stats['range'] = stats['max'] - stats['min']
        stats['iqr'] = stats['75%'] - stats['25%']
        stats['cv'] = (stats['std'] / stats['mean']) * 100
        
        return stats
    
    def group_analysis(self,
                       group_by: Union[str, List[str]],
                       agg_column: str,
                       agg_functions: Union[str, List[str]] = ['mean', 'sum', 'count'],
                       sort_by: Optional[str] = None,
                       ascending: bool = False) -> pd.DataFrame:
        if self.df is None:
            raise ValueError("没有数据可分析，请先设置数据")
        
        if isinstance(group_by, str):
            group_by = [group_by]
        
        if isinstance(agg_functions, str):
            agg_functions = [agg_functions]
        
        result = self.df.groupby(group_by)[agg_column].agg(agg_functions).round(2)
        result.columns = [f'{agg_column}_{func}' for func in agg_functions]
        result = result.reset_index()
        
        if sort_by:
            result = result.sort_values(by=sort_by, ascending=ascending)
        
        return result
    
    def multi_group_analysis(self,
                             group_by: Union[str, List[str]],
                             agg_dict: Dict[str, List[str]]) -> pd.DataFrame:
        if self.df is None:
            raise ValueError("没有数据可分析，请先设置数据")
        
        if isinstance(group_by, str):
            group_by = [group_by]
        
        result = self.df.groupby(group_by).agg(agg_dict).round(2)
        result.columns = ['_'.join(col).strip() for col in result.columns.values]
        result = result.reset_index()
        
        return result
    
    def time_series_analysis(self,
                             date_column: str,
                             value_column: str,
                             freq: str = 'M',
                             agg_func: str = 'sum') -> pd.DataFrame:
        if self.df is None:
            raise ValueError("没有数据可分析，请先设置数据")
        
        df_copy = self.df.copy()
        df_copy[date_column] = pd.to_datetime(df_copy[date_column])
        df_copy = df_copy.set_index(date_column)
        
        result = df_copy.resample(freq)[value_column].agg(agg_func)
        result = result.reset_index()
        result.columns = [date_column, value_column]
        
        result['period_start'] = result[date_column]
        result['period_end'] = result[date_column] + pd.tseries.frequencies.to_offset(freq)
        
        if freq in ['M', 'MS']:
            result['year'] = result[date_column].dt.year
            result['month'] = result[date_column].dt.month
            result['year_month'] = result[date_column].dt.strftime('%Y-%m')
        elif freq in ['Q', 'QS']:
            result['year'] = result[date_column].dt.year
            result['quarter'] = result[date_column].dt.quarter
        elif freq in ['W', 'W-SUN']:
            result['year'] = result[date_column].dt.year
            result['week'] = result[date_column].dt.isocalendar().week
        
        return result
    
    def time_series_decomposition(self,
                                  date_column: str,
                                  value_column: str,
                                  freq: str = 'M') -> Dict:
        if self.df is None:
            raise ValueError("没有数据可分析，请先设置数据")
        
        ts_data = self.time_series_analysis(date_column, value_column, freq)
        ts_data = ts_data.set_index(date_column)
        
        values = ts_data[value_column]
        
        decomposition = {
            'trend': values.rolling(window=3, center=True).mean(),
            'seasonal': None,
            'residual': None
        }
        
        if len(values) >= 12:
            try:
                from statsmodels.tsa.seasonal import seasonal_decompose
                result = seasonal_decompose(values, model='additive', period=min(12, len(values)//2))
                decomposition['trend'] = result.trend
                decomposition['seasonal'] = result.seasonal
                decomposition['residual'] = result.resid
            except:
                pass
        
        return decomposition
    
    def correlation_analysis(self,
                             columns: Optional[List[str]] = None,
                             method: str = 'pearson') -> pd.DataFrame:
        if self.df is None:
            raise ValueError("没有数据可分析，请先设置数据")
        
        if columns is None:
            numeric_df = self.df.select_dtypes(include=[np.number])
        else:
            numeric_df = self.df[columns]
        
        return numeric_df.corr(method=method)
    
    def correlation_with_target(self,
                                target_column: str,
                                method: str = 'pearson',
                                columns: Optional[List[str]] = None) -> pd.Series:
        if self.df is None:
            raise ValueError("没有数据可分析，请先设置数据")
        
        if columns is None:
            numeric_df = self.df.select_dtypes(include=[np.number])
        else:
            numeric_df = self.df[columns]
        
        correlations = {}
        for col in numeric_df.columns:
            if col != target_column:
                corr = numeric_df[col].corr(numeric_df[target_column], method=method)
                correlations[col] = corr
        
        return pd.Series(correlations).sort_values(ascending=False)
    
    def pivot_table(self,
                    index: Union[str, List[str]],
                    columns: Union[str, List[str]],
                    values: str,
                    aggfunc: Union[str, List[str]] = 'sum',
                    fill_value: Optional[Union[int, float]] = None) -> pd.DataFrame:
        if self.df is None:
            raise ValueError("没有数据可分析，请先设置数据")
        
        pivot = pd.pivot_table(
            self.df,
            index=index,
            columns=columns,
            values=values,
            aggfunc=aggfunc,
            fill_value=fill_value
        )
        
        return pivot
    
    def cross_tabulation(self,
                         column1: str,
                         column2: str,
                         normalize: Optional[str] = None) -> pd.DataFrame:
        if self.df is None:
            raise ValueError("没有数据可分析，请先设置数据")
        
        return pd.crosstab(
            self.df[column1],
            self.df[column2],
            normalize=normalize
        )
    
    def category_distribution(self,
                              column: str,
                              top_n: Optional[int] = None) -> pd.DataFrame:
        if self.df is None:
            raise ValueError("没有数据可分析，请先设置数据")
        
        dist = self.df[column].value_counts().reset_index()
        dist.columns = [column, 'count']
        dist['percentage'] = (dist['count'] / dist['count'].sum() * 100).round(2)
        dist['cumulative_percentage'] = dist['percentage'].cumsum().round(2)
        
        if top_n:
            dist = dist.head(top_n)
        
        return dist
    
    def sales_analysis(self,
                       date_column: str = '购买时间',
                       amount_column: str = '销售金额',
                       category_column: str = '产品类别',
                       region_column: str = '地区') -> Dict:
        if self.df is None:
            raise ValueError("没有数据可分析，请先设置数据")
        
        results = {}
        
        results['total_sales'] = self.df[amount_column].sum()
        results['total_orders'] = len(self.df)
        results['average_order_value'] = self.df[amount_column].mean()
        results['median_order_value'] = self.df[amount_column].median()
        
        results['sales_by_category'] = self.group_analysis(
            category_column, amount_column, ['sum', 'mean', 'count'],
            sort_by=f'{amount_column}_sum'
        )
        
        results['sales_by_region'] = self.group_analysis(
            region_column, amount_column, ['sum', 'mean', 'count'],
            sort_by=f'{amount_column}_sum'
        )
        
        results['monthly_sales'] = self.time_series_analysis(
            date_column, amount_column, freq='M'
        )
        
        return results
    
    def user_behavior_analysis(self,
                               user_column: str = '用户ID',
                               amount_column: str = '销售金额',
                               date_column: str = '购买时间') -> Dict:
        if self.df is None:
            raise ValueError("没有数据可分析，请先设置数据")
        
        results = {}
        
        user_stats = self.df.groupby(user_column).agg({
            amount_column: ['sum', 'mean', 'count'],
            date_column: ['min', 'max']
        })
        user_stats.columns = ['total_spent', 'avg_order_value', 'order_count', 
                              'first_purchase', 'last_purchase']
        user_stats = user_stats.reset_index()
        
        results['user_stats'] = user_stats
        
        results['total_users'] = len(user_stats)
        results['avg_orders_per_user'] = user_stats['order_count'].mean()
        results['avg_spent_per_user'] = user_stats['total_spent'].mean()
        
        results['user_segments'] = pd.cut(
            user_stats['total_spent'],
            bins=[0, 100, 500, 1000, 5000, float('inf')],
            labels=['低价值', '中低价值', '中价值', '中高价值', '高价值']
        ).value_counts().reset_index()
        results['user_segments'].columns = ['segment', 'user_count']
        
        results['top_customers'] = user_stats.nlargest(10, 'total_spent')
        
        return results
    
    def product_performance_analysis(self,
                                     category_column: str = '产品类别',
                                     amount_column: str = '销售金额',
                                     quantity_column: str = '购买数量',
                                     rating_column: str = '用户评分') -> Dict:
        if self.df is None:
            raise ValueError("没有数据可分析，请先设置数据")
        
        results = {}
        
        agg_dict = {
            amount_column: ['sum', 'mean', 'count'],
            quantity_column: ['sum', 'mean'],
            rating_column: ['mean', 'std']
        }
        
        results['category_performance'] = self.multi_group_analysis(
            category_column, agg_dict
        )
        
        results['category_performance'] = results['category_performance'].sort_values(
            by=f'{amount_column}_sum', ascending=False
        )
        
        results['best_selling'] = results['category_performance'].head(5)
        results['worst_selling'] = results['category_performance'].tail(5)
        
        results['highest_rated'] = results['category_performance'].nlargest(
            5, f'{rating_column}_mean'
        )
        
        return results
    
    def regional_analysis(self,
                          region_column: str = '地区',
                          amount_column: str = '销售金额',
                          category_column: str = '产品类别') -> Dict:
        if self.df is None:
            raise ValueError("没有数据可分析，请先设置数据")
        
        results = {}
        
        results['regional_sales'] = self.group_analysis(
            region_column, amount_column, ['sum', 'mean', 'count'],
            sort_by=f'{amount_column}_sum'
        )
        
        results['regional_category_pivot'] = self.pivot_table(
            index=region_column,
            columns=category_column,
            values=amount_column,
            aggfunc='sum',
            fill_value=0
        )
        
        results['top_regions'] = results['regional_sales'].head(5)
        
        return results
    
    def generate_report(self) -> Dict:
        if self.df is None:
            raise ValueError("没有数据可分析，请先设置数据")
        
        report = {
            'data_overview': {
                'total_records': len(self.df),
                'total_columns': len(self.df.columns),
                'date_range': None,
                'missing_values': self.df.isnull().sum().to_dict()
            },
            'descriptive_stats': None,
            'sales_analysis': None,
            'user_analysis': None,
            'product_analysis': None,
            'regional_analysis': None
        }
        
        if '购买时间' in self.df.columns:
            report['data_overview']['date_range'] = {
                'start': str(self.df['购买时间'].min()),
                'end': str(self.df['购买时间'].max())
            }
        
        try:
            report['descriptive_stats'] = self.descriptive_statistics()
        except:
            pass
        
        try:
            report['sales_analysis'] = self.sales_analysis()
        except:
            pass
        
        try:
            report['user_analysis'] = self.user_behavior_analysis()
        except:
            pass
        
        try:
            report['product_analysis'] = self.product_performance_analysis()
        except:
            pass
        
        try:
            report['regional_analysis'] = self.regional_analysis()
        except:
            pass
        
        return report
    
    def display_analysis_summary(self) -> None:
        report = self.generate_report()
        
        print("=" * 70)
        print("数据分析报告摘要")
        print("=" * 70)
        
        print("\n【数据概览】")
        print(f"  总记录数: {report['data_overview']['total_records']}")
        print(f"  总列数: {report['data_overview']['total_columns']}")
        if report['data_overview']['date_range']:
            print(f"  时间范围: {report['data_overview']['date_range']['start']} 至 {report['data_overview']['date_range']['end']}")
        
        if report['sales_analysis']:
            print("\n【销售分析】")
            sales = report['sales_analysis']
            print(f"  总销售额: ¥{sales['total_sales']:,.2f}")
            print(f"  总订单数: {sales['total_orders']}")
            print(f"  平均订单金额: ¥{sales['average_order_value']:,.2f}")
        
        if report['user_analysis']:
            print("\n【用户分析】")
            users = report['user_analysis']
            print(f"  总用户数: {users['total_users']}")
            print(f"  人均订单数: {users['avg_orders_per_user']:.2f}")
            print(f"  人均消费: ¥{users['avg_spent_per_user']:,.2f}")
        
        if report['product_analysis']:
            print("\n【产品类别TOP5】")
            top_products = report['product_analysis']['best_selling']
            for i, row in top_products.iterrows():
                print(f"  {row['产品类别']}: ¥{row['销售金额_sum']:,.2f}")
        
        if report['regional_analysis']:
            print("\n【地区销售TOP5】")
            top_regions = report['regional_analysis']['top_regions']
            for i, row in top_regions.iterrows():
                print(f"  {row['地区']}: ¥{row['销售金额_sum']:,.2f}")
        
        print("\n" + "=" * 70)
