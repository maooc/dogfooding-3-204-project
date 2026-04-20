"""
可视化模块
基础图表、高级图表、多子图布局和图表美化
使用纯Matplotlib实现（符合原题技术栈要求）
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from typing import List, Optional, Tuple, Dict, Any, Union
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 设置中文字体 - 使用系统可用字体
plt.rcParams['font.sans-serif'] = ['Heiti SC', 'Hiragino Sans GB', 'Arial Unicode MS', 'DejaVu Sans', 'sans-serif']
plt.rcParams['axes.unicode_minus'] = False

# 设置样式 - 使用matplotlib内置样式
plt.style.use('ggplot')


class DataVisualizer:
    """数据可视化器类"""
    
    # 预定义配色方案
    COLOR_PALETTES = {
        'default': ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c', '#e67e22', '#95a5a6'],
        'pastel': ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99', '#ff99cc', '#c2c2f0', '#ffb3e6', '#c4e17f'],
        'dark': ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2', '#7f7f7f'],
        'bright': ['#e41a1c', '#377eb8', '#4daf4a', '#984ea3', '#ff7f00', '#ffff33', '#a65628', '#f781bf']
    }
    
    def __init__(self, figsize: Tuple[int, int] = (12, 8), dpi: int = 100):
        """
        初始化可视化器
        
        Args:
            figsize: 默认图表尺寸
            dpi: 分辨率
        """
        self.figsize = figsize
        self.dpi = dpi
        self.figures: List[plt.Figure] = []
        self.color_palette = self.COLOR_PALETTES['default']
        
    def _get_colors(self, n: int) -> List[str]:
        """获取颜色列表"""
        colors = self.color_palette
        if n <= len(colors):
            return colors[:n]
        # 如果颜色不够，循环使用
        return [colors[i % len(colors)] for i in range(n)]
    
    def _apply_style(self, ax, title: str = '', xlabel: str = '', ylabel: str = '',
                    legend: bool = True, grid: bool = True) -> None:
        """应用图表样式"""
        ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        
        if legend:
            ax.legend(loc='best', fontsize=10)
        
        if grid:
            ax.grid(True, alpha=0.3, linestyle='--')
        
        # 调整布局
        plt.tight_layout()
    
    def _save_figure(self, fig: plt.Figure, filename: str, output_dir: str = 'output') -> str:
        """保存图表"""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        filepath = output_path / filename
        fig.savefig(filepath, dpi=self.dpi, bbox_inches='tight', facecolor='white')
        logger.info(f"图表已保存: {filepath}")
        return str(filepath)
    
    # ==================== 基础图表 ====================
    
    def line_chart(self,
                   data: pd.DataFrame,
                   x_col: str,
                   y_col: Union[str, List[str]],
                   title: str = '折线图',
                   xlabel: str = '',
                   ylabel: str = '',
                   marker: str = 'o',
                   figsize: Optional[Tuple[int, int]] = None,
                   save_path: Optional[str] = None) -> plt.Figure:
        """
        绘制折线图
        
        Args:
            data: 数据框
            x_col: X轴列
            y_col: Y轴列（可以是单列或多列）
            title: 标题
            xlabel: X轴标签
            ylabel: Y轴标签
            marker: 标记样式
            figsize: 图表尺寸
            save_path: 保存路径
            
        Returns:
            plt.Figure: 图表对象
        """
        fig, ax = plt.subplots(figsize=figsize or self.figsize)
        
        if isinstance(y_col, str):
            y_col = [y_col]
        
        colors = self._get_colors(len(y_col))
        
        for i, col in enumerate(y_col):
            ax.plot(data[x_col], data[col], marker=marker, linewidth=2,
                   label=col, color=colors[i], markersize=6)
        
        self._apply_style(ax, title, xlabel or x_col, ylabel or '值')
        
        # 如果X轴是日期，格式化显示
        if pd.api.types.is_datetime64_any_dtype(data[x_col]):
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
            plt.xticks(rotation=45)
        
        if save_path:
            self._save_figure(fig, save_path)
        
        self.figures.append(fig)
        return fig
    
    def bar_chart(self,
                  data: pd.DataFrame,
                  x_col: str,
                  y_col: str,
                  title: str = '柱状图',
                  xlabel: str = '',
                  ylabel: str = '',
                  horizontal: bool = False,
                  color: Optional[str] = None,
                  figsize: Optional[Tuple[int, int]] = None,
                  save_path: Optional[str] = None) -> plt.Figure:
        """
        绘制柱状图
        
        Args:
            data: 数据框
            x_col: X轴列（类别）
            y_col: Y轴列（数值）
            title: 标题
            horizontal: 是否水平显示
            color: 颜色
            figsize: 图表尺寸
            save_path: 保存路径
            
        Returns:
            plt.Figure: 图表对象
        """
        fig, ax = plt.subplots(figsize=figsize or self.figsize)
        
        colors = color or self.color_palette[0]
        
        if horizontal:
            ax.barh(data[x_col], data[y_col], color=colors, alpha=0.8)
        else:
            ax.bar(data[x_col], data[y_col], color=colors, alpha=0.8)
        
        self._apply_style(ax, title, xlabel or x_col, ylabel or y_col)
        
        if not horizontal:
            plt.xticks(rotation=45, ha='right')
        
        if save_path:
            self._save_figure(fig, save_path)
        
        self.figures.append(fig)
        return fig
    
    def grouped_bar_chart(self,
                         data: pd.DataFrame,
                         x_col: str,
                         y_cols: List[str],
                         title: str = '分组柱状图',
                         xlabel: str = '',
                         ylabel: str = '',
                         figsize: Optional[Tuple[int, int]] = None,
                         save_path: Optional[str] = None) -> plt.Figure:
        """
        绘制分组柱状图
        
        Args:
            data: 数据框
            x_col: X轴列（类别）
            y_cols: 多组Y轴列
            title: 标题
            figsize: 图表尺寸
            save_path: 保存路径
            
        Returns:
            plt.Figure: 图表对象
        """
        fig, ax = plt.subplots(figsize=figsize or self.figsize)
        
        x = np.arange(len(data[x_col]))
        width = 0.8 / len(y_cols)
        colors = self._get_colors(len(y_cols))
        
        for i, col in enumerate(y_cols):
            offset = width * (i - len(y_cols) / 2 + 0.5)
            ax.bar(x + offset, data[col], width, label=col, color=colors[i], alpha=0.8)
        
        ax.set_xticks(x)
        ax.set_xticklabels(data[x_col], rotation=45, ha='right')
        
        self._apply_style(ax, title, xlabel or x_col, ylabel or '值')
        
        if save_path:
            self._save_figure(fig, save_path)
        
        self.figures.append(fig)
        return fig
    
    def pie_chart(self,
                  data: pd.DataFrame,
                  label_col: str,
                  value_col: str,
                  title: str = '饼图',
                  explode: Optional[List[float]] = None,
                  figsize: Optional[Tuple[int, int]] = None,
                  save_path: Optional[str] = None) -> plt.Figure:
        """
        绘制饼图
        
        Args:
            data: 数据框
            label_col: 标签列
            value_col: 数值列
            title: 标题
            explode: 突出显示某些扇区
            figsize: 图表尺寸
            save_path: 保存路径
            
        Returns:
            plt.Figure: 图表对象
        """
        fig, ax = plt.subplots(figsize=figsize or (10, 10))
        
        colors = self._get_colors(len(data))
        
        wedges, texts, autotexts = ax.pie(
            data[value_col],
            labels=data[label_col],
            autopct='%1.1f%%',
            colors=colors,
            explode=explode,
            shadow=True,
            startangle=90,
            textprops={'fontsize': 10}
        )
        
        ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
        
        if save_path:
            self._save_figure(fig, save_path)
        
        self.figures.append(fig)
        return fig
    
    def scatter_plot(self,
                    data: pd.DataFrame,
                    x_col: str,
                    y_col: str,
                    color_col: Optional[str] = None,
                    size_col: Optional[str] = None,
                    title: str = '散点图',
                    xlabel: str = '',
                    ylabel: str = '',
                    figsize: Optional[Tuple[int, int]] = None,
                    save_path: Optional[str] = None) -> plt.Figure:
        """
        绘制散点图
        
        Args:
            data: 数据框
            x_col: X轴列
            y_col: Y轴列
            color_col: 颜色分组列
            size_col: 大小分组列
            title: 标题
            figsize: 图表尺寸
            save_path: 保存路径
            
        Returns:
            plt.Figure: 图表对象
        """
        fig, ax = plt.subplots(figsize=figsize or self.figsize)
        
        if color_col:
            categories = data[color_col].unique()
            colors = self._get_colors(len(categories))
            
            for i, cat in enumerate(categories):
                mask = data[color_col] == cat
                sizes = data.loc[mask, size_col] * 50 if size_col else 50
                ax.scatter(data.loc[mask, x_col], data.loc[mask, y_col],
                          c=colors[i], label=cat, s=sizes, alpha=0.6, edgecolors='white')
        else:
            sizes = data[size_col] * 50 if size_col else 50
            ax.scatter(data[x_col], data[y_col], s=sizes, alpha=0.6, 
                      color=self.color_palette[0], edgecolors='white')
        
        self._apply_style(ax, title, xlabel or x_col, ylabel or y_col)
        
        if save_path:
            self._save_figure(fig, save_path)
        
        self.figures.append(fig)
        return fig
    
    # ==================== 高级图表 ====================
    
    def heatmap(self,
               data: Union[pd.DataFrame, np.ndarray],
               title: str = '热力图',
               annot: bool = True,
               fmt: str = '.2f',
               cmap: str = 'YlOrRd',
               figsize: Optional[Tuple[int, int]] = None,
               save_path: Optional[str] = None) -> plt.Figure:
        """
        绘制热力图
        
        Args:
            data: 相关性矩阵或数据
            title: 标题
            annot: 是否显示数值
            fmt: 数值格式
            cmap: 颜色映射
            figsize: 图表尺寸
            save_path: 保存路径
            
        Returns:
            plt.Figure: 图表对象
        """
        fig, ax = plt.subplots(figsize=figsize or (10, 8))
        
        # 使用matplotlib的imshow实现热力图
        if isinstance(data, pd.DataFrame):
            values = data.values
            row_labels = data.index
            col_labels = data.columns
        else:
            values = data
            row_labels = range(len(values))
            col_labels = range(len(values[0]) if len(values.shape) > 1 else 1)
        
        im = ax.imshow(values, cmap=cmap, aspect='auto')
        
        # 设置刻度 - 确保标签是字符串列表
        ax.set_xticks(np.arange(len(col_labels)))
        ax.set_yticks(np.arange(len(row_labels)))
        ax.set_xticklabels(list(col_labels), fontsize=10)
        ax.set_yticklabels(list(row_labels), fontsize=10)
        
        # 旋转x轴标签
        plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")
        
        # 添加数值标注
        if annot:
            for i in range(len(row_labels)):
                for j in range(len(col_labels)):
                    text = ax.text(j, i, format(values[i, j], fmt),
                                  ha="center", va="center", color="black", fontsize=8)
        
        # 添加颜色条
        cbar = ax.figure.colorbar(im, ax=ax, shrink=0.8)
        
        ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
        
        if save_path:
            self._save_figure(fig, save_path)
        
        self.figures.append(fig)
        return fig
    
    def box_plot(self,
                data: pd.DataFrame,
                x_col: Optional[str] = None,
                y_col: Optional[str] = None,
                title: str = '箱线图',
                figsize: Optional[Tuple[int, int]] = None,
                save_path: Optional[str] = None) -> plt.Figure:
        """
        绘制箱线图
        
        Args:
            data: 数据框
            x_col: X轴列（类别）
            y_col: Y轴列（数值）
            title: 标题
            figsize: 图表尺寸
            save_path: 保存路径
            
        Returns:
            plt.Figure: 图表对象
        """
        fig, ax = plt.subplots(figsize=figsize or self.figsize)
        
        if x_col and y_col:
            # 按类别分组绘制箱线图
            categories = data[x_col].unique()
            box_data = [data[data[x_col] == cat][y_col].values for cat in categories]
            bp = ax.boxplot(box_data, labels=categories, patch_artist=True)
            for patch, color in zip(bp['boxes'], self.color_palette[:len(categories)]):
                patch.set_facecolor(color)
                patch.set_alpha(0.7)
            ax.set_xlabel(x_col)
            ax.set_ylabel(y_col)
        elif y_col:
            # 单列箱线图
            bp = ax.boxplot(data[y_col].values, patch_artist=True)
            bp['boxes'][0].set_facecolor(self.color_palette[0])
            bp['boxes'][0].set_alpha(0.7)
            ax.set_ylabel(y_col)
        else:
            # 所有数值列
            numeric_cols = list(data.select_dtypes(include=[np.number]).columns)
            box_data = [data[col].values for col in numeric_cols]
            bp = ax.boxplot(box_data, labels=numeric_cols, patch_artist=True)
            for patch, color in zip(bp['boxes'], self.color_palette[:len(numeric_cols)]):
                patch.set_facecolor(color)
                patch.set_alpha(0.7)
        
        ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
        ax.grid(True, alpha=0.3, linestyle='--')
        
        if save_path:
            self._save_figure(fig, save_path)
        
        self.figures.append(fig)
        return fig
    
    def violin_plot(self,
                   data: pd.DataFrame,
                   x_col: str,
                   y_col: str,
                   title: str = '小提琴图',
                   figsize: Optional[Tuple[int, int]] = None,
                   save_path: Optional[str] = None) -> plt.Figure:
        """
        绘制小提琴图
        
        Args:
            data: 数据框
            x_col: X轴列（类别）
            y_col: Y轴列（数值）
            title: 标题
            figsize: 图表尺寸
            save_path: 保存路径
            
        Returns:
            plt.Figure: 图表对象
        """
        fig, ax = plt.subplots(figsize=figsize or self.figsize)
        
        # 使用matplotlib实现小提琴图效果（使用箱线图+分布模拟）
        categories = data[x_col].unique()
        positions = range(1, len(categories) + 1)
        
        for i, cat in enumerate(categories):
            values = data[data[x_col] == cat][y_col].values
            # 绘制简化版小提琴图（使用直方图近似）
            parts = ax.violinplot([values], positions=[i+1], showmeans=True, showmedians=True)
            for pc in parts['bodies']:
                pc.set_facecolor(self.color_palette[i % len(self.color_palette)])
                pc.set_alpha(0.7)
        
        ax.set_xticks(positions)
        ax.set_xticklabels(categories)
        ax.set_xlabel(x_col)
        ax.set_ylabel(y_col)
        ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
        ax.grid(True, alpha=0.3, linestyle='--')
        
        if save_path:
            self._save_figure(fig, save_path)
        
        self.figures.append(fig)
        return fig
    
    def histogram(self,
                 data: pd.DataFrame,
                 col: str,
                 bins: int = 30,
                 title: str = '直方图',
                 xlabel: str = '',
                 kde: bool = True,
                 figsize: Optional[Tuple[int, int]] = None,
                 save_path: Optional[str] = None) -> plt.Figure:
        """
        绘制直方图
        
        Args:
            data: 数据框
            col: 数值列
            bins: 箱数
            title: 标题
            kde: 是否显示核密度估计
            figsize: 图表尺寸
            save_path: 保存路径
            
        Returns:
            plt.Figure: 图表对象
        """
        fig, ax = plt.subplots(figsize=figsize or self.figsize)
        
        # 使用matplotlib绘制直方图
        values = data[col].dropna().values
        n, bins_edges, patches = ax.hist(values, bins=bins, alpha=0.7, color=self.color_palette[0], edgecolor='white')
        
        # 添加核密度估计线（简化版，使用高斯平滑）
        if kde and len(values) > 1:
            # 简单的高斯核密度估计实现
            x_range = np.linspace(values.min(), values.max(), 100)
            bandwidth = (values.max() - values.min()) / 10
            kde_values = []
            for x in x_range:
                kernel = np.exp(-0.5 * ((values - x) / bandwidth) ** 2)
                kde_values.append(np.sum(kernel) / (len(values) * bandwidth * np.sqrt(2 * np.pi)))
            kde_values = np.array(kde_values) * len(values) * (bins_edges[1] - bins_edges[0])
            ax.plot(x_range, kde_values, color='red', linewidth=2, label='KDE')
            ax.legend()
        
        ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
        ax.set_xlabel(xlabel or col)
        ax.set_ylabel('频数')
        ax.grid(True, alpha=0.3, linestyle='--')
        
        if save_path:
            self._save_figure(fig, save_path)
        
        self.figures.append(fig)
        return fig
    
    # ==================== 多子图布局 ====================
    
    def create_subplots(self,
                       nrows: int,
                       ncols: int,
                       figsize: Optional[Tuple[int, int]] = None) -> Tuple[plt.Figure, np.ndarray]:
        """
        创建多子图布局
        
        Args:
            nrows: 行数
            ncols: 列数
            figsize: 图表尺寸
            
        Returns:
            Tuple[plt.Figure, np.ndarray]: 图表对象和子图数组
        """
        figsize = figsize or (self.figsize[0] * ncols, self.figsize[1] * nrows)
        fig, axes = plt.subplots(nrows, ncols, figsize=figsize, dpi=self.dpi)
        
        if nrows * ncols == 1:
            axes = np.array([axes])
        
        self.figures.append(fig)
        return fig, axes.flatten() if hasattr(axes, 'flatten') else axes
    
    def create_dashboard(self,
                        data: pd.DataFrame,
                        charts_config: List[Dict[str, Any]],
                        figsize: Tuple[int, int] = (20, 12),
                        title: str = '数据看板',
                        save_path: Optional[str] = None) -> plt.Figure:
        """
        创建仪表板（多图组合）
        
        Args:
            data: 数据框
            charts_config: 图表配置列表
            figsize: 图表尺寸
            title: 总标题
            save_path: 保存路径
            
        Returns:
            plt.Figure: 图表对象
        """
        n_charts = len(charts_config)
        ncols = 2
        nrows = (n_charts + 1) // 2
        
        fig, axes = plt.subplots(nrows, ncols, figsize=figsize, dpi=self.dpi)
        axes = axes.flatten() if hasattr(axes, 'flatten') else [axes]
        
        for idx, config in enumerate(charts_config):
            if idx >= len(axes):
                break
                
            ax = axes[idx]
            chart_type = config.get('type', 'bar')
            
            if chart_type == 'bar':
                ax.bar(data[config['x']], data[config['y']], color=self.color_palette[0])
            elif chart_type == 'line':
                ax.plot(data[config['x']], data[config['y']], marker='o', color=self.color_palette[0])
            elif chart_type == 'pie':
                ax.pie(data[config['y']], labels=data[config['x']], autopct='%1.1f%%')
            
            ax.set_title(config.get('title', f'图表 {idx+1}'), fontsize=12, fontweight='bold')
            ax.set_xlabel(config.get('xlabel', config['x']))
            ax.set_ylabel(config.get('ylabel', config['y']))
            
            if chart_type != 'pie':
                ax.grid(True, alpha=0.3)
        
        # 隐藏多余的子图
        for idx in range(n_charts, len(axes)):
            axes[idx].set_visible(False)
        
        fig.suptitle(title, fontsize=16, fontweight='bold', y=0.995)
        plt.tight_layout()
        
        if save_path:
            self._save_figure(fig, save_path)
        
        self.figures.append(fig)
        return fig
    
    def show_all(self) -> None:
        """显示所有图表"""
        plt.show()
    
    def close_all(self) -> None:
        """关闭所有图表"""
        for fig in self.figures:
            plt.close(fig)
        self.figures.clear()
        logger.info("所有图表已关闭")


if __name__ == "__main__":
    # 测试代码
    print("可视化模块测试")
    print("=" * 60)
    
    # 创建测试数据
    np.random.seed(42)
    dates = pd.date_range('2023-01-01', periods=12, freq='M')
    test_data = pd.DataFrame({
        '月份': dates,
        '销售额': np.random.randint(100, 500, 12),
        '利润': np.random.randint(20, 100, 12),
        '类别': ['A', 'B', 'C', 'D'] * 3
    })
    
    viz = DataVisualizer()
    
    # 测试折线图
    viz.line_chart(test_data, '月份', ['销售额', '利润'], title='月度销售趋势', save_path='line_test.png')
    
    # 测试柱状图
    viz.bar_chart(test_data, '类别', '销售额', title='各类别销售额', save_path='bar_test.png')
    
    # 测试饼图
    pie_data = test_data.groupby('类别')['销售额'].sum().reset_index()
    viz.pie_chart(pie_data, '类别', '销售额', title='销售额占比', save_path='pie_test.png')
    
    print("\n可视化模块测试完成！")
    print("图表已保存到 output 目录")
