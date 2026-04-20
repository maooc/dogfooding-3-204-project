import pandas as pd
import numpy as np
from typing import Optional, List, Dict, Any, Union


class SalesAnalyzer:
    def __init__(self, df: Optional[pd.DataFrame] = None):
        self.data: Optional[pd.DataFrame] = df.copy() if df is not None else None

    def set_data(self, df: pd.DataFrame) -> None:
        self.data = df.copy()

    def descriptive_stats(self, columns: Optional[List[str]] = None) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("请先设置数据")

        target_columns = columns if columns else self.data.select_dtypes(include=[np.number]).columns.tolist()
        stats = self.data[target_columns].describe().T
        stats['range'] = stats['max'] - stats['min']
        stats['cv'] = stats['std'] / stats['mean']
        return stats.round(2)

    def group_analysis(self, group_cols: Union[str, List[str]], 
                       agg_cols: Optional[Union[str, List[str]]] = None,
                       agg_funcs: List[str] = ['count', 'sum', 'mean', 'median']) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("请先设置数据")

        if agg_cols is None:
            agg_cols = self.data.select_dtypes(include=[np.number]).columns.tolist()

        result = self.data.groupby(group_cols)[agg_cols].agg(agg_funcs)
        return result.round(2)

    def time_series_analysis(self, date_col: str, value_col: str, 
                             freq: str = 'M') -> pd.DataFrame:
        if self.data is None:
            raise ValueError("请先设置数据")

        data = self.data.copy()
        data[date_col] = pd.to_datetime(data[date_col])
        data = data.set_index(date_col)
        
        freq_mapping = {
            'D': '每日', 'W': '每周', 'M': '每月', 'Q': '每季度', 'Y': '每年',
            'H': '每小时'
        }
        
        ts_data = data[value_col].resample(freq).agg(['count', 'sum', 'mean', 'min', 'max'])
        ts_data['growth_rate'] = ts_data['sum'].pct_change() * 100
        ts_data['ma7'] = ts_data['sum'].rolling(window=7, min_periods=1).mean() if freq == 'D' else None
        
        print(f"时间序列分析 ({freq_mapping.get(freq, freq)})")
        return ts_data.round(2)

    def correlation_analysis(self, columns: Optional[List[str]] = None,
                             method: str = 'pearson') -> pd.DataFrame:
        if self.data is None:
            raise ValueError("请先设置数据")

        target_columns = columns if columns else self.data.select_dtypes(include=[np.number]).columns.tolist()
        corr_matrix = self.data[target_columns].corr(method=method)
        return corr_matrix.round(4)

    def create_pivot_table(self, index: Union[str, List[str]],
                           columns: Union[str, List[str]],
                           values: str,
                           aggfunc: str = 'sum') -> pd.DataFrame:
        if self.data is None:
            raise ValueError("请先设置数据")

        pivot = pd.pivot_table(
            self.data,
            index=index,
            columns=columns,
            values=values,
            aggfunc=aggfunc,
            fill_value=0,
            margins=True,
            margins_name='合计'
        )
        return pivot.round(2)

    def top_n_analysis(self, group_col: str, value_col: str, n: int = 10,
                       ascending: bool = False) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("请先设置数据")

        result = self.data.groupby(group_col)[value_col].sum().sort_values(ascending=ascending).head(n)
        return result.to_frame().round(2)

    def customer_analysis(self, customer_id_col: str, value_col: str) -> Dict[str, Any]:
        if self.data is None:
            raise ValueError("请先设置数据")

        customer_stats = self.data.groupby(customer_id_col).agg({
            value_col: ['sum', 'count', 'mean'],
        }).round(2)
        
        customer_stats.columns = ['消费总额', '购买次数', '平均客单价']
        
        rfm = {
            'total_customers': len(customer_stats),
            'avg_order_value': customer_stats['平均客单价'].mean().round(2),
            'avg_orders_per_customer': customer_stats['购买次数'].mean().round(2),
            'avg_lifetime_value': customer_stats['消费总额'].mean().round(2),
            'top_customers': customer_stats.sort_values('消费总额', ascending=False).head(10),
            'customer_distribution': customer_stats
        }
        
        print(f"客户分析完成，共 {rfm['total_customers']} 个客户")
        return rfm

    def category_performance(self, category_col: str, value_col: str) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("请先设置数据")

        category_stats = self.data.groupby(category_col).agg({
            value_col: ['sum', 'count', 'mean'],
        }).round(2)
        
        category_stats.columns = ['销售总额', '订单数量', '平均单价']
        category_stats['占比'] = (category_stats['销售总额'] / category_stats['销售总额'].sum() * 100).round(2)
        category_stats = category_stats.sort_values('销售总额', ascending=False)
        
        return category_stats

    def region_analysis(self, region_col: str, value_col: str) -> pd.DataFrame:
        if self.data is None:
            raise ValueError("请先设置数据")

        region_stats = self.data.groupby(region_col).agg({
            value_col: ['sum', 'count', 'mean'],
        }).round(2)
        
        region_stats.columns = ['地区销售额', '订单数量', '平均客单价']
        region_stats['销售占比'] = (region_stats['地区销售额'] / region_stats['地区销售额'].sum() * 100).round(2)
        region_stats = region_stats.sort_values('地区销售额', ascending=False)
        
        return region_stats

    def user_behavior_analysis(self, customer_id_col: str, date_col: str, value_col: str) -> Dict[str, Any]:
        if self.data is None:
            raise ValueError("请先设置数据")

        data = self.data.copy()
        data[date_col] = pd.to_datetime(data[date_col])
        
        user_orders = data.groupby(customer_id_col).agg({
            date_col: ['min', 'max', 'count'],
            value_col: ['sum', 'mean']
        }).round(2)
        
        user_orders.columns = ['首次购买时间', '最近购买时间', '购买次数', '消费总额', '平均客单价']
        user_orders['购买周期(天)'] = (user_orders['最近购买时间'] - user_orders['首次购买时间']).dt.days
        user_orders['复购率'] = user_orders['购买次数'] > 1
        
        behavior = {
            '用户总数': len(user_orders),
            '复购用户数': int(user_orders['复购率'].sum()),
            '复购率(%)': round(user_orders['复购率'].mean() * 100, 2),
            '人均购买次数': round(user_orders['购买次数'].mean(), 2),
            '人均消费总额': round(user_orders['消费总额'].mean(), 2),
            '平均购买周期(天)': round(user_orders['购买周期(天)'].mean(), 2),
            
            '用户分层': {
                '高价值用户(>500元)': int(len(user_orders[user_orders['消费总额'] > 500])),
                '中价值用户(200-500元)': int(len(user_orders[(user_orders['消费总额'] >= 200) & (user_orders['消费总额'] <= 500)])),
                '低价值用户(<200元)': int(len(user_orders[user_orders['消费总额'] < 200]))
            },
            
            '购买频次分布': {
                '购买1次': int(len(user_orders[user_orders['购买次数'] == 1])),
                '购买2-3次': int(len(user_orders[(user_orders['购买次数'] >= 2) & (user_orders['购买次数'] <= 3)])),
                '购买4次以上': int(len(user_orders[user_orders['购买次数'] >= 4]))
            },
            
            '时间段偏好': self._get_time_preference(data, date_col),
            '用户详情': user_orders
        }
        
        return behavior

    def _get_time_preference(self, data: pd.DataFrame, date_col: str) -> Dict[str, Any]:
        data['小时'] = data[date_col].dt.hour
        data['星期'] = data[date_col].dt.day_name()
        
        hour_mapping = {
            '凌晨(0-6点)': len(data[data['小时'].between(0, 6)]),
            '上午(7-12点)': len(data[data['小时'].between(7, 12)]),
            '下午(13-18点)': len(data[data['小时'].between(13, 18)]),
            '晚上(19-23点)': len(data[data['小时'].between(19, 23)])
        }
        
        weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        weekday_name_cn = {'Monday': '周一', 'Tuesday': '周二', 'Wednesday': '周三', 
                           'Thursday': '周四', 'Friday': '周五', 'Saturday': '周六', 'Sunday': '周日'}
        weekday_dist = data['星期'].value_counts()
        weekday_dist = {weekday_name_cn[k]: int(weekday_dist.get(k, 0)) for k in weekday_order}
        
        return {
            '时段分布': hour_mapping,
            '星期分布': weekday_dist
        }

    def print_user_behavior_report(self, behavior: Dict[str, Any]) -> None:
        print("=" * 60)
        print("👤 用户行为模式分析报告")
        print("=" * 60)
        
        print(f"\n📊 用户总体概览:")
        print(f"  - 用户总数: {behavior['用户总数']:,} 人")
        print(f"  - 复购用户数: {behavior['复购用户数']} 人")
        print(f"  - 复购率: {behavior['复购率(%)']}%")
        print(f"  - 人均购买次数: {behavior['人均购买次数']} 次")
        print(f"  - 人均消费总额: ¥{behavior['人均消费总额']}")
        print(f"  - 平均购买周期: {behavior['平均购买周期(天)']} 天")
        
        print(f"\n💎 用户价值分层:")
        for tier, count in behavior['用户分层'].items():
            print(f"  - {tier}: {count} 人 ({count/behavior['用户总数']*100:.1f}%)")
        
        print(f"\n🔄 购买频次分布:")
        for freq, count in behavior['购买频次分布'].items():
            print(f"  - {freq}: {count} 人 ({count/behavior['用户总数']*100:.1f}%)")
        
        print(f"\n⏰ 购买时间段偏好:")
        for period, count in behavior['时间段偏好']['时段分布'].items():
            print(f"  - {period}: {count} 单")
        
        print(f"\n📅 购买星期分布:")
        for day, count in behavior['时间段偏好']['星期分布'].items():
            print(f"  - {day}: {count} 单")
        
        print("=" * 60)

    def print_summary_report(self) -> None:
        if self.data is None:
            raise ValueError("请先设置数据")

        print("=" * 60)
        print("电商销售数据分析报告")
        print("=" * 60)
        
        total_sales = self.data['销售金额'].sum().round(2)
        total_orders = len(self.data)
        avg_order_value = self.data['销售金额'].mean().round(2)
        
        print(f"\n总体概览:")
        print(f"  - 总销售额: ¥{total_sales:,.2f}")
        print(f"  - 总订单数: {total_orders:,}")
        print(f"  - 平均客单价: ¥{avg_order_value:.2f}")
        
        if '产品类别' in self.data.columns:
            print(f"\n  - 产品类别数: {self.data['产品类别'].nunique()}")
        if '用户ID' in self.data.columns:
            print(f"  - 客户总数: {self.data['用户ID'].nunique():,}")
        if '地区' in self.data.columns:
            print(f"  - 覆盖地区数: {self.data['地区'].nunique()}")
        
        print("\n" + "=" * 60)
