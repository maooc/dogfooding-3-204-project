"""
数据分析模块
描述性统计、分组聚合、时间序列、相关性和透视表分析
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Union, Tuple
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def _linregress(x, y):
    """
    使用NumPy实现简单线性回归
    替代scipy.stats.linregress
    """
    x = np.array(x)
    y = np.array(y)
    n = len(x)
    
    # 计算均值
    x_mean = np.mean(x)
    y_mean = np.mean(y)
    
    # 计算斜率和截距
    xy_mean = np.mean(x * y)
    xx_mean = np.mean(x * x)
    
    slope = (xy_mean - x_mean * y_mean) / (xx_mean - x_mean ** 2)
    intercept = y_mean - slope * x_mean
    
    # 计算R值
    y_pred = slope * x + intercept
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - y_mean) ** 2)
    r_value = np.sqrt(1 - ss_res / ss_tot) if ss_tot > 0 else 0
    
    return slope, intercept, r_value

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class DataAnalyzer:
    """数据分析器类"""
    
    def __init__(self, data: pd.DataFrame):
        """
        初始化数据分析器
        
        Args:
            data: 待分析的数据框
        """
        self.data = data.copy()
        self.analysis_results: Dict[str, any] = {}
        
    # ==================== 描述性统计分析 ====================
    
    def descriptive_stats(self, 
                          columns: Optional[List[str]] = None,
                          include_all: bool = True) -> pd.DataFrame:
        """
        描述性统计分析
        
        Args:
            columns: 指定分析的列，None表示所有数值列
            include_all: 是否包含所有统计量
            
        Returns:
            pd.DataFrame: 描述性统计结果
        """
        if columns is None:
            columns = self.data.select_dtypes(include=[np.number]).columns.tolist()
        
        # 基础统计
        desc = self.data[columns].describe()
        
        if include_all:
            # 添加更多统计量
            additional_stats = pd.DataFrame(index=columns)
            additional_stats['偏度'] = self.data[columns].skew()
            additional_stats['峰度'] = self.data[columns].kurtosis()
            additional_stats['变异系数'] = self.data[columns].std() / self.data[columns].mean()
            additional_stats['范围'] = self.data[columns].max() - self.data[columns].min()
            additional_stats['中位数'] = self.data[columns].median()
            
            # 百分位数
            additional_stats['Q10'] = self.data[columns].quantile(0.10)
            additional_stats['Q90'] = self.data[columns].quantile(0.90)
            
            # 合并结果
            desc = pd.concat([desc, additional_stats.T])
        
        self.analysis_results['descriptive_stats'] = desc
        logger.info("描述性统计分析完成")
        return desc
    
    def categorical_summary(self, columns: Optional[List[str]] = None) -> Dict[str, pd.DataFrame]:
        """
        类别变量汇总统计
        
        Args:
            columns: 指定分析的列
            
        Returns:
            Dict: 各列的类别统计
        """
        if columns is None:
            columns = self.data.select_dtypes(include=['object', 'category']).columns.tolist()
        
        summaries = {}
        for col in columns:
            if col in self.data.columns:
                value_counts = self.data[col].value_counts()
                percentages = self.data[col].value_counts(normalize=True) * 100
                
                summary = pd.DataFrame({
                    '计数': value_counts,
                    '百分比': percentages.round(2),
                    '累积百分比': percentages.cumsum().round(2)
                })
                summaries[col] = summary
        
        self.analysis_results['categorical_summary'] = summaries
        logger.info(f"类别变量分析完成: {len(summaries)} 列")
        return summaries
    
    # ==================== 分组聚合分析 ====================
    
    def group_by_analysis(self,
                          group_cols: Union[str, List[str]],
                          agg_cols: List[str],
                          agg_funcs: Union[str, List[str], Dict[str, List[str]]] = 'sum',
                          sort_by: Optional[str] = None,
                          ascending: bool = False) -> pd.DataFrame:
        """
        分组聚合分析
        
        Args:
            group_cols: 分组列
            agg_cols: 聚合列
            agg_funcs: 聚合函数
            sort_by: 排序列
            ascending: 是否升序
            
        Returns:
            pd.DataFrame: 分组聚合结果
        """
        if isinstance(group_cols, str):
            group_cols = [group_cols]
        
        result = self.data.groupby(group_cols)[agg_cols].agg(agg_funcs)
        
        # 展平多级列名
        if isinstance(result.columns, pd.MultiIndex):
            result.columns = ['_'.join(col).strip() for col in result.columns.values]
        
        # 重置索引
        result = result.reset_index()
        
        # 排序
        if sort_by and sort_by in result.columns:
            result = result.sort_values(by=sort_by, ascending=ascending)
        
        key = f"groupby_{'_'.join(group_cols)}"
        self.analysis_results[key] = result
        logger.info(f"分组聚合分析完成: {group_cols}")
        return result
    
    def multi_level_groupby(self,
                            group_cols: List[str],
                            value_col: str,
                            agg_funcs: List[str] = None) -> pd.DataFrame:
        """
        多级分组分析
        
        Args:
            group_cols: 多级分组列
            value_col: 值列
            agg_funcs: 聚合函数列表
            
        Returns:
            pd.DataFrame: 透视表形式的结果
        """
        if agg_funcs is None:
            agg_funcs = ['count', 'sum', 'mean', 'std', 'min', 'max']
        
        result = self.data.groupby(group_cols)[value_col].agg(agg_funcs).reset_index()
        
        logger.info(f"多级分组分析完成: {group_cols}")
        return result
    
    # ==================== 时间序列分析 ====================
    
    def time_series_analysis(self,
                            date_col: str,
                            value_col: str,
                            freq: str = 'M',
                            agg_func: str = 'sum') -> pd.DataFrame:
        """
        时间序列分析
        
        Args:
            date_col: 日期列名
            value_col: 数值列名
            freq: 时间频率 ('D', 'W', 'M', 'Q', 'Y')
            agg_func: 聚合函数
            
        Returns:
            pd.DataFrame: 时间序列分析结果
        """
        # 确保日期格式正确
        self.data[date_col] = pd.to_datetime(self.data[date_col])
        
        # 设置日期索引
        df_ts = self.data.set_index(date_col)
        
        # 重采样
        if agg_func == 'sum':
            resampled = df_ts[value_col].resample(freq).sum()
        elif agg_func == 'mean':
            resampled = df_ts[value_col].resample(freq).mean()
        elif agg_func == 'count':
            resampled = df_ts[value_col].resample(freq).count()
        else:
            resampled = df_ts[value_col].resample(freq).agg(agg_func)
        
        # 创建结果DataFrame
        result = pd.DataFrame({
            'period': resampled.index,
            value_col: resampled.values
        })
        
        # 计算同比和环比
        if len(result) > 1:
            result['环比'] = result[value_col].pct_change() * 100
        if len(result) > 12:
            result['同比'] = result[value_col].pct_change(periods=12) * 100
        
        # 计算移动平均
        result['MA3'] = result[value_col].rolling(window=3).mean()
        result['MA6'] = result[value_col].rolling(window=6).mean()
        
        # 趋势分析
        if len(result) > 2:
            x = np.arange(len(result))
            y = result[value_col].values
            slope, intercept, r_value = _linregress(x, y)
            result['trend'] = slope * x + intercept
            result['trend_slope'] = slope
        
        self.analysis_results['time_series'] = result
        logger.info(f"时间序列分析完成: 频率={freq}")
        return result
    
    def trend_analysis(self, date_col: str, value_col: str) -> Dict[str, any]:
        """
        趋势分析
        
        Args:
            date_col: 日期列
            value_col: 数值列
            
        Returns:
            Dict: 趋势分析结果
        """
        self.data[date_col] = pd.to_datetime(self.data[date_col])
        
        # 按时间排序
        df_sorted = self.data.sort_values(date_col)
        
        # 线性回归趋势
        x = np.arange(len(df_sorted))
        y = df_sorted[value_col].values
        slope, intercept, r_value = _linregress(x, y)
        
        # 判断趋势
        trend_direction = '上升' if slope > 0 else '下降' if slope < 0 else '平稳'
        
        result = {
            'slope': slope,
            'intercept': intercept,
            'r_squared': r_value ** 2,
            'trend_direction': trend_direction,
            'trend_strength': abs(r_value)
        }
        
        self.analysis_results['trend'] = result
        logger.info(f"趋势分析完成: {trend_direction}趋势 (R²={r_value**2:.4f})")
        return result
    
    # ==================== 相关性分析 ====================
    
    def correlation_analysis(self, 
                            columns: Optional[List[str]] = None,
                            method: str = 'pearson') -> pd.DataFrame:
        """
        相关性分析
        
        Args:
            columns: 分析的列
            method: 相关系数方法 ('pearson', 'spearman', 'kendall')
            
        Returns:
            pd.DataFrame: 相关系数矩阵
        """
        if columns is None:
            columns = self.data.select_dtypes(include=[np.number]).columns.tolist()
        
        corr_matrix = self.data[columns].corr(method=method)
        
        self.analysis_results['correlation'] = corr_matrix
        logger.info(f"相关性分析完成: 方法={method}")
        return corr_matrix
    
    def correlation_with_target(self,
                                 target_col: str,
                                 columns: Optional[List[str]] = None,
                                 method: str = 'pearson') -> pd.DataFrame:
        """
        计算与目标变量的相关性
        
        Args:
            target_col: 目标变量列
            columns: 特征列
            method: 相关系数方法
            
        Returns:
            pd.DataFrame: 相关性排序结果
        """
        if columns is None:
            columns = self.data.select_dtypes(include=[np.number]).columns.tolist()
            columns = [c for c in columns if c != target_col]
        
        correlations = []
        for col in columns:
            if col in self.data.columns:
                corr = self.data[col].corr(self.data[target_col], method=method)
                correlations.append({
                    'feature': col,
                    'correlation': corr,
                    'abs_correlation': abs(corr)
                })
        
        result = pd.DataFrame(correlations).sort_values('abs_correlation', ascending=False)
        
        self.analysis_results['correlation_with_target'] = result
        logger.info(f"目标变量相关性分析完成")
        return result
    
    # ==================== 数据透视表 ====================
    
    def create_pivot_table(self,
                          index: Union[str, List[str]],
                          columns: Optional[Union[str, List[str]]] = None,
                          values: Optional[Union[str, List[str]]] = None,
                          aggfunc: Union[str, List[str]] = 'sum',
                          fill_value: any = 0,
                          margins: bool = False) -> pd.DataFrame:
        """
        创建数据透视表
        
        Args:
            index: 行索引
            columns: 列索引
            values: 值字段
            aggfunc: 聚合函数
            fill_value: 填充值
            margins: 是否添加总计
            
        Returns:
            pd.DataFrame: 透视表
        """
        pivot = pd.pivot_table(
            self.data,
            index=index,
            columns=columns,
            values=values,
            aggfunc=aggfunc,
            fill_value=fill_value,
            margins=margins
        )
        
        key = f"pivot_{str(index)}_{str(columns)}"
        self.analysis_results[key] = pivot
        logger.info(f"透视表创建完成")
        return pivot
    
    def cross_tabulation(self,
                        index_col: str,
                        col_col: str,
                        value_col: Optional[str] = None,
                        aggfunc = 'count',
                        normalize: bool = False) -> pd.DataFrame:
        """
        交叉表分析
        
        Args:
            index_col: 行变量
            col_col: 列变量
            value_col: 值变量
            aggfunc: 聚合函数
            normalize: 是否归一化
            
        Returns:
            pd.DataFrame: 交叉表
        """
        if value_col:
            crosstab = pd.crosstab(
                self.data[index_col],
                self.data[col_col],
                values=self.data[value_col],
                aggfunc=aggfunc,
                normalize=normalize if isinstance(normalize, str) else 'all' if normalize else False
            )
        else:
            crosstab = pd.crosstab(
                self.data[index_col],
                self.data[col_col],
                normalize=normalize if isinstance(normalize, str) else 'all' if normalize else False
            )
        
        self.analysis_results['crosstab'] = crosstab
        logger.info(f"交叉表分析完成: {index_col} × {col_col}")
        return crosstab
    
    # ==================== RFM分析（电商专用） ====================
    
    def rfm_analysis(self,
                    customer_col: str,
                    date_col: str,
                    amount_col: str,
                    reference_date: Optional[datetime] = None) -> pd.DataFrame:
        """
        RFM分析（客户价值分析）
        
        Args:
            customer_col: 客户ID列
            date_col: 购买日期列
            amount_col: 金额列
            reference_date: 参考日期（默认为数据最大日期）
            
        Returns:
            pd.DataFrame: RFM分析结果
        """
        # 确保日期格式正确
        df = self.data.copy()
        df[date_col] = pd.to_datetime(df[date_col])
        
        if reference_date is None:
            reference_date = df[date_col].max()
        
        # 过滤掉金额为空的记录
        df = df[df[amount_col].notna()]
        
        # 计算RFM指标
        rfm = df.groupby(customer_col).agg({
            date_col: lambda x: (reference_date - x.max()).days,  # Recency
            amount_col: ['sum', 'count']  # Monetary (sum) and Frequency (count)
        }).reset_index()
        
        # 展平多级列名
        rfm.columns = [customer_col, 'Recency', 'Monetary', 'Frequency']
        
        # 确保有足够的数据进行分箱
        if len(rfm) < 5:
            logger.warning("RFM分析: 客户数量不足，无法完成分析")
            return rfm
        
        # RFM评分（1-5分）- 使用try-except处理分箱失败的情况
        try:
            # Recency: 越小越好，所以反转标签
            rfm['R_Score'] = pd.qcut(rfm['Recency'], 5, labels=[5, 4, 3, 2, 1], duplicates='drop')
        except ValueError:
            # 如果分箱失败，使用等宽分箱
            rfm['R_Score'] = pd.cut(rfm['Recency'], 5, labels=[5, 4, 3, 2, 1])
        
        try:
            # Frequency: 越大越好
            rfm['F_Score'] = pd.qcut(rfm['Frequency'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5], duplicates='drop')
        except ValueError:
            rfm['F_Score'] = pd.cut(rfm['Frequency'], 5, labels=[1, 2, 3, 4, 5])
        
        try:
            # Monetary: 越大越好
            rfm['M_Score'] = pd.qcut(rfm['Monetary'], 5, labels=[1, 2, 3, 4, 5], duplicates='drop')
        except ValueError:
            rfm['M_Score'] = pd.cut(rfm['Monetary'], 5, labels=[1, 2, 3, 4, 5])
        
        # 将分数转为数值类型
        rfm['R_Score'] = rfm['R_Score'].astype(int)
        rfm['F_Score'] = rfm['F_Score'].astype(int)
        rfm['M_Score'] = rfm['M_Score'].astype(int)
        
        # RFM综合得分
        rfm['RFM_Score'] = rfm['R_Score'].astype(str) + rfm['F_Score'].astype(str) + rfm['M_Score'].astype(str)
        
        # 计算RFM总分
        rfm['RFM_Total'] = rfm['R_Score'] + rfm['F_Score'] + rfm['M_Score']
        
        # 客户分层 - 简化版规则
        def segment_customers(row):
            r, f, m = row['R_Score'], row['F_Score'], row['M_Score']
            if r >= 4 and f >= 4 and m >= 4:
                return '重要价值客户'
            elif r >= 3 and f >= 3 and m >= 3:
                return '重要保持客户'
            elif r >= 4 and f <= 2:
                return '重要发展客户'
            elif r <= 2 and f >= 3:
                return '重要挽留客户'
            elif m >= 4:
                return '一般价值客户'
            else:
                return '低价值客户'
        
        rfm['Segment'] = rfm.apply(segment_customers, axis=1)
        
        self.analysis_results['rfm'] = rfm
        logger.info(f"RFM分析完成: {len(rfm)} 个客户")
        return rfm
    
    def get_all_results(self) -> Dict[str, any]:
        """获取所有分析结果"""
        return self.analysis_results


if __name__ == "__main__":
    # 测试代码
    print("数据分析模块测试")
    print("=" * 60)
    
    # 创建测试数据
    np.random.seed(42)
    dates = pd.date_range('2023-01-01', periods=100, freq='D')
    test_data = pd.DataFrame({
        '日期': dates,
        '类别': np.random.choice(['A', 'B', 'C'], 100),
        '销售额': np.random.normal(1000, 200, 100),
        '数量': np.random.randint(10, 100, 100)
    })
    
    analyzer = DataAnalyzer(test_data)
    
    # 测试描述性统计
    print("\n描述性统计:")
    print(analyzer.descriptive_stats())
    
    # 测试分组聚合
    print("\n分组聚合:")
    print(analyzer.group_by_analysis('类别', ['销售额', '数量'], ['sum', 'mean']))
    
    # 测试时间序列
    print("\n时间序列分析:")
    print(analyzer.time_series_analysis('日期', '销售额', freq='M'))
    
    # 测试相关性
    print("\n相关性分析:")
    print(analyzer.correlation_analysis())
    
    print("\n数据分析模块测试完成！")
