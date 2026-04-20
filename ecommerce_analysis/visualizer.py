import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from typing import Optional, Union, List, Tuple, Dict
import os
import warnings

warnings.filterwarnings('ignore')

def get_chinese_font():
    chinese_fonts = [
        'PingFang SC', 'Heiti SC', 'STHeiti', 'SimHei', 
        'Microsoft YaHei', 'WenQuanYi Micro Hei',
        'Noto Sans CJK SC', 'Source Han Sans CN',
        'Arial Unicode MS', 'Hiragino Sans GB'
    ]
    available_fonts = [f.name for f in fm.fontManager.ttflist]
    for font in chinese_fonts:
        if font in available_fonts:
            return font
    return 'DejaVu Sans'

CHINESE_FONT = get_chinese_font()
plt.rcParams['font.sans-serif'] = [CHINESE_FONT, 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.family'] = 'sans-serif'

class DataVisualizer:
    def __init__(self, df: Optional[pd.DataFrame] = None, style: str = 'seaborn-v0_8-whitegrid'):
        self.df = df
        self.fig = None
        self.ax = None
        self.style = style
        
        try:
            plt.style.use(style)
        except:
            plt.style.use('seaborn-v0_8-whitegrid')
        
        plt.rcParams['font.sans-serif'] = [CHINESE_FONT, 'DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
        
        self.colors = plt.cm.Set3(np.linspace(0, 1, 12))
        self.output_dir = 'ecommerce_analysis/output'
        
    def set_data(self, df: pd.DataFrame) -> None:
        self.df = df
        
    def set_output_dir(self, output_dir: str) -> None:
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
    def _setup_figure(self, figsize: Tuple[int, int] = (10, 6)) -> Tuple[plt.Figure, plt.Axes]:
        self.fig, self.ax = plt.subplots(figsize=figsize)
        return self.fig, self.ax
    
    def _add_labels(self, title: str, xlabel: str, ylabel: str, 
                    fontsize: int = 12, title_fontsize: int = 14) -> None:
        if self.ax is not None:
            self.ax.set_title(title, fontsize=title_fontsize, fontweight='bold', pad=15, fontname=CHINESE_FONT)
            self.ax.set_xlabel(xlabel, fontsize=fontsize, fontname=CHINESE_FONT)
            self.ax.set_ylabel(ylabel, fontsize=fontsize, fontname=CHINESE_FONT)
    
    def _add_legend(self, loc: str = 'best', fontsize: int = 10) -> None:
        if self.ax is not None and self.ax.get_legend_handles_labels()[0]:
            self.ax.legend(loc=loc, fontsize=fontsize, framealpha=0.9)
    
    def _rotate_labels(self, rotation: int = 45, ha: str = 'right') -> None:
        if self.ax is not None:
            plt.setp(self.ax.get_xticklabels(), rotation=rotation, ha=ha)
    
    def _beautify(self) -> None:
        if self.ax is not None:
            self.ax.spines['top'].set_visible(False)
            self.ax.spines['right'].set_visible(False)
            self.ax.grid(True, alpha=0.3, linestyle='--')
    
    def save_figure(self, filename: str, dpi: int = 300, bbox_inches: str = 'tight') -> str:
        if self.fig is None:
            raise ValueError("没有可保存的图表")
        
        os.makedirs(self.output_dir, exist_ok=True)
        filepath = os.path.join(self.output_dir, filename)
        self.fig.savefig(filepath, dpi=dpi, bbox_inches=bbox_inches, facecolor='white')
        print(f"图表已保存: {filepath}")
        
        return filepath
    
    def close_figure(self) -> None:
        if self.fig is not None:
            plt.close(self.fig)
            self.fig = None
            self.ax = None
    
    def line_plot(self, x: Union[str, List], y: Union[str, List],
                  title: str = '折线图', xlabel: str = '', ylabel: str = '',
                  marker: str = 'o', linewidth: int = 2,
                  figsize: Tuple[int, int] = (10, 6),
                  color: Optional[str] = None,
                  label: Optional[str] = None) -> plt.Figure:
        
        self._setup_figure(figsize)
        
        if isinstance(x, str) and isinstance(y, str):
            if self.df is None:
                raise ValueError("需要DataFrame来使用列名")
            x_data = self.df[x]
            y_data = self.df[y]
        else:
            x_data = x
            y_data = y
        
        self.ax.plot(x_data, y_data, marker=marker, linewidth=linewidth, 
                     color=color, label=label)
        
        self._add_labels(title, xlabel, ylabel)
        self._add_legend()
        self._beautify()
        
        return self.fig
    
    def multi_line_plot(self, x: str, y_columns: List[str],
                        title: str = '多线折线图', xlabel: str = '', ylabel: str = '',
                        figsize: Tuple[int, int] = (12, 6),
                        markers: Optional[List[str]] = None) -> plt.Figure:
        
        if self.df is None:
            raise ValueError("需要DataFrame来使用列名")
        
        self._setup_figure(figsize)
        
        if markers is None:
            markers = ['o', 's', '^', 'D', 'v', '<', '>', 'p', '*', 'h']
        
        for i, col in enumerate(y_columns):
            marker = markers[i % len(markers)]
            self.ax.plot(self.df[x], self.df[col], marker=marker, 
                        label=col, linewidth=2, markersize=6)
        
        self._add_labels(title, xlabel, ylabel)
        self._add_legend()
        self._rotate_labels()
        self._beautify()
        
        return self.fig
    
    def bar_plot(self, x: Union[str, List], y: Union[str, List],
                 title: str = '柱状图', xlabel: str = '', ylabel: str = '',
                 figsize: Tuple[int, int] = (10, 6),
                 color: Optional[Union[str, List]] = None,
                 horizontal: bool = False,
                 show_values: bool = False) -> plt.Figure:
        
        self._setup_figure(figsize)
        
        if isinstance(x, str) and isinstance(y, str):
            if self.df is None:
                raise ValueError("需要DataFrame来使用列名")
            x_data = self.df[x]
            y_data = self.df[y]
        else:
            x_data = x
            y_data = y
        
        if horizontal:
            bars = self.ax.barh(x_data, y_data, color=color)
            self._add_labels(title, ylabel, xlabel)
        else:
            bars = self.ax.bar(x_data, y_data, color=color)
            self._add_labels(title, xlabel, ylabel)
        
        if show_values:
            for bar in bars:
                height = bar.get_height() if not horizontal else bar.get_width()
                if horizontal:
                    self.ax.text(height, bar.get_y() + bar.get_height()/2,
                               f'{height:.0f}', va='center', ha='left', fontsize=9)
                else:
                    self.ax.text(bar.get_x() + bar.get_width()/2, height,
                               f'{height:.0f}', va='bottom', ha='center', fontsize=9)
        
        self._rotate_labels()
        self._beautify()
        
        return self.fig
    
    def grouped_bar_plot(self, x: str, y: str, group_by: str,
                         title: str = '分组柱状图', xlabel: str = '', ylabel: str = '',
                         figsize: Tuple[int, int] = (12, 6)) -> plt.Figure:
        
        if self.df is None:
            raise ValueError("需要DataFrame来使用列名")
        
        self._setup_figure(figsize)
        
        pivot_data = self.df.pivot_table(index=x, columns=group_by, values=y, aggfunc='sum')
        pivot_data.plot(kind='bar', ax=self.ax, width=0.8)
        
        self._add_labels(title, xlabel, ylabel)
        self._add_legend()
        self._rotate_labels()
        self._beautify()
        
        return self.fig
    
    def pie_chart(self, values: Union[str, List], labels: Union[str, List],
                  title: str = '饼图',
                  figsize: Tuple[int, int] = (10, 8),
                  explode: Optional[List[float]] = None,
                  show_percentage: bool = True,
                  startangle: float = 90) -> plt.Figure:
        
        self._setup_figure(figsize)
        
        if isinstance(values, str) and isinstance(labels, str):
            if self.df is None:
                raise ValueError("需要DataFrame来使用列名")
            values_data = self.df[values]
            labels_data = self.df[labels]
        else:
            values_data = values
            labels_data = labels
        
        if explode is None:
            explode = [0.05] * len(values_data)
        
        wedges, texts, autotexts = self.ax.pie(
            values_data, labels=labels_data, autopct='%1.1f%%' if show_percentage else '',
            explode=explode, startangle=startangle, colors=self.colors,
            wedgeprops=dict(width=0.7, edgecolor='white')
        )
        
        self.ax.set_title(title, fontsize=14, fontweight='bold', pad=15, fontname=CHINESE_FONT)
        
        for text in texts:
            text.set_fontsize(10)
            text.set_fontname(CHINESE_FONT)
        for autotext in autotexts:
            autotext.set_fontsize(9)
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        return self.fig
    
    def scatter_plot(self, x: Union[str, List], y: Union[str, List],
                     title: str = '散点图', xlabel: str = '', ylabel: str = '',
                     figsize: Tuple[int, int] = (10, 8),
                     color: Optional[Union[str, List]] = None,
                     size: Optional[Union[int, List]] = None,
                     alpha: float = 0.6) -> plt.Figure:
        
        self._setup_figure(figsize)
        
        if isinstance(x, str) and isinstance(y, str):
            if self.df is None:
                raise ValueError("需要DataFrame来使用列名")
            x_data = self.df[x]
            y_data = self.df[y]
        else:
            x_data = x
            y_data = y
        
        scatter = self.ax.scatter(x_data, y_data, c=color, s=size, alpha=alpha, 
                                  cmap='viridis', edgecolors='white', linewidth=0.5)
        
        self._add_labels(title, xlabel, ylabel)
        self._beautify()
        
        if color is not None and isinstance(color, str) and hasattr(self.df, color):
            cbar = plt.colorbar(scatter, ax=self.ax)
            cbar.set_label(color, fontsize=10)
        
        return self.fig
    
    def heatmap(self, data: Optional[pd.DataFrame] = None,
                title: str = '热力图',
                figsize: Tuple[int, int] = (10, 8),
                cmap: str = 'YlOrRd',
                annot: bool = True,
                fmt: str = '.2f') -> plt.Figure:
        
        if data is None:
            if self.df is None:
                raise ValueError("需要数据来绘制热力图")
            data = self.df.select_dtypes(include=[np.number]).corr()
        
        self._setup_figure(figsize)
        
        im = self.ax.imshow(data, cmap=cmap, aspect='auto')
        
        self.ax.set_xticks(np.arange(len(data.columns)))
        self.ax.set_yticks(np.arange(len(data.index)))
        self.ax.set_xticklabels(data.columns)
        self.ax.set_yticklabels(data.index)
        
        if annot:
            for i in range(len(data.index)):
                for j in range(len(data.columns)):
                    text = self.ax.text(j, i, format(data.iloc[i, j], fmt),
                                       ha='center', va='center', color='black', fontsize=9)
        
        self.ax.set_title(title, fontsize=14, fontweight='bold', pad=15, fontname=CHINESE_FONT)
        
        cbar = plt.colorbar(im, ax=self.ax)
        
        self._rotate_labels()
        
        return self.fig
    
    def box_plot(self, data: Union[str, List, pd.DataFrame],
                 title: str = '箱线图', xlabel: str = '', ylabel: str = '',
                 figsize: Tuple[int, int] = (10, 6),
                 vert: bool = True,
                 showfliers: bool = True) -> plt.Figure:
        
        self._setup_figure(figsize)
        
        if isinstance(data, str):
            if self.df is None:
                raise ValueError("需要DataFrame来使用列名")
            data = [self.df[data]]
        elif isinstance(data, pd.DataFrame):
            data = [data[col].dropna() for col in data.columns]
        elif isinstance(data, list) and len(data) > 0 and isinstance(data[0], (int, float)):
            data = [data]
        
        bp = self.ax.boxplot(data, vert=vert, showfliers=showfliers,
                            patch_artist=True, notch=True)
        
        for patch, color in zip(bp['boxes'], self.colors):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)
        
        self._add_labels(title, xlabel, ylabel)
        self._beautify()
        
        return self.fig
    
    def violin_plot(self, data: Union[str, List, pd.DataFrame],
                    title: str = '小提琴图', xlabel: str = '', ylabel: str = '',
                    figsize: Tuple[int, int] = (12, 6)) -> plt.Figure:
        
        self._setup_figure(figsize)
        
        if isinstance(data, str):
            if self.df is None:
                raise ValueError("需要DataFrame来使用列名")
            data = [self.df[data]]
            positions = [1]
        elif isinstance(data, pd.DataFrame):
            data = [data[col].dropna() for col in data.columns]
            positions = range(1, len(data) + 1)
        else:
            positions = range(1, len(data) + 1)
        
        parts = self.ax.violinplot(data, positions=positions, showmeans=True, showmedians=True)
        
        for pc in parts['bodies']:
            pc.set_facecolor(self.colors[0])
            pc.set_alpha(0.7)
        
        self._add_labels(title, xlabel, ylabel)
        self._beautify()
        
        return self.fig
    
    def histogram(self, data: Union[str, List],
                  title: str = '直方图', xlabel: str = '', ylabel: str = '频数',
                  figsize: Tuple[int, int] = (10, 6),
                  bins: int = 30,
                  color: Optional[str] = None,
                  show_kde: bool = True,
                  show_mean: bool = True) -> plt.Figure:
        
        self._setup_figure(figsize)
        
        if isinstance(data, str):
            if self.df is None:
                raise ValueError("需要DataFrame来使用列名")
            data = self.df[data]
        
        n, bins_edges, patches = self.ax.hist(data, bins=bins, color=color, 
                                               alpha=0.7, edgecolor='white', linewidth=0.5)
        
        if show_kde:
            pass
        
        if show_mean:
            mean_val = data.mean()
            self.ax.axvline(mean_val, color='green', linestyle='--', linewidth=2, 
                           label=f'均值: {mean_val:.2f}')
        
        self._add_labels(title, xlabel, ylabel)
        self._add_legend()
        self._beautify()
        
        return self.fig
    
    def subplots_grid(self, plots_config: List[Dict],
                      title: str = '多图表展示',
                      figsize: Tuple[int, int] = (15, 10),
                      ncols: int = 2) -> plt.Figure:
        
        n_plots = len(plots_config)
        nrows = (n_plots + ncols - 1) // ncols
        
        self.fig, axes = plt.subplots(nrows, ncols, figsize=figsize)
        self.fig.suptitle(title, fontsize=16, fontweight='bold', y=1.02)
        
        if n_plots == 1:
            axes = np.array([axes])
        
        axes = axes.flatten()
        
        for i, config in enumerate(plots_config):
            ax = axes[i]
            plot_type = config.get('type', 'line')
            data = config.get('data')
            
            if plot_type == 'line':
                ax.plot(data['x'], data['y'], marker='o')
            elif plot_type == 'bar':
                ax.bar(data['x'], data['y'])
            elif plot_type == 'pie':
                ax.pie(data['values'], labels=data['labels'], autopct='%1.1f%%')
            elif plot_type == 'scatter':
                ax.scatter(data['x'], data['y'], alpha=0.6)
            elif plot_type == 'hist':
                ax.hist(data['values'], bins=config.get('bins', 20))
            
            ax.set_title(config.get('title', f'图表 {i+1}'), fontname=CHINESE_FONT)
            if 'xlabel' in config:
                ax.set_xlabel(config['xlabel'], fontname=CHINESE_FONT)
            if 'ylabel' in config:
                ax.set_ylabel(config['ylabel'], fontname=CHINESE_FONT)
        
        for j in range(i + 1, len(axes)):
            axes[j].set_visible(False)
        
        plt.tight_layout()
        
        return self.fig
    
    def sales_trend_plot(self, date_column: str = '购买时间',
                         amount_column: str = '销售金额',
                         freq: str = 'M',
                         title: str = '销售趋势图',
                         figsize: Tuple[int, int] = (14, 6)) -> plt.Figure:
        
        if self.df is None:
            raise ValueError("需要DataFrame来绘制销售趋势图")
        
        df_copy = self.df.copy()
        df_copy[date_column] = pd.to_datetime(df_copy[date_column])
        df_copy = df_copy.set_index(date_column)
        
        monthly_sales = df_copy.resample(freq)[amount_column].sum()
        
        self._setup_figure(figsize)
        
        self.ax.plot(monthly_sales.index, monthly_sales.values, marker='o', 
                    linewidth=2, markersize=8, color='#2E86AB')
        
        self.ax.fill_between(monthly_sales.index, monthly_sales.values, alpha=0.3)
        
        self._add_labels(title, '时间', '销售额 (元)')
        self._rotate_labels()
        self._beautify()
        
        for i, (date, value) in enumerate(zip(monthly_sales.index, monthly_sales.values)):
            if i % 2 == 0:
                self.ax.annotate(f'{value/10000:.1f}万', 
                               xy=(date, value), xytext=(0, 10),
                               textcoords='offset points', ha='center', fontsize=9)
        
        return self.fig
    
    def category_sales_plot(self, category_column: str = '产品类别',
                            amount_column: str = '销售金额',
                            title: str = '产品类别销售分析',
                            figsize: Tuple[int, int] = (12, 6),
                            top_n: int = 10) -> plt.Figure:
        
        if self.df is None:
            raise ValueError("需要DataFrame来绘制类别销售图")
        
        category_sales = self.df.groupby(category_column)[amount_column].sum().sort_values(ascending=False).head(top_n)
        
        self._setup_figure(figsize)
        
        colors = plt.cm.Spectral(np.linspace(0, 1, len(category_sales)))
        bars = self.ax.bar(range(len(category_sales)), category_sales.values, color=colors)
        
        self.ax.set_xticks(range(len(category_sales)))
        self.ax.set_xticklabels(category_sales.index)
        
        self._add_labels(title, '产品类别', '销售额 (元)')
        self._rotate_labels()
        self._beautify()
        
        for bar, value in zip(bars, category_sales.values):
            self.ax.text(bar.get_x() + bar.get_width()/2, bar.get_height(),
                        f'{value/10000:.1f}万', va='bottom', ha='center', fontsize=9)
        
        return self.fig
    
    def regional_sales_plot(self, region_column: str = '地区',
                            amount_column: str = '销售金额',
                            title: str = '地区销售分布',
                            figsize: Tuple[int, int] = (12, 8),
                            top_n: int = 10) -> plt.Figure:
        
        if self.df is None:
            raise ValueError("需要DataFrame来绘制地区销售图")
        
        regional_sales = self.df.groupby(region_column)[amount_column].sum().sort_values(ascending=True).tail(top_n)
        
        self._setup_figure(figsize)
        
        colors = plt.cm.coolwarm(np.linspace(0, 1, len(regional_sales)))
        bars = self.ax.barh(range(len(regional_sales)), regional_sales.values, color=colors)
        
        self.ax.set_yticks(range(len(regional_sales)))
        self.ax.set_yticklabels(regional_sales.index)
        
        self._add_labels(title, '销售额 (元)', '地区')
        self._beautify()
        
        for bar, value in zip(bars, regional_sales.values):
            self.ax.text(value, bar.get_y() + bar.get_height()/2,
                        f' ¥{value/10000:.1f}万', va='center', ha='left', fontsize=9)
        
        return self.fig
    
    def user_segment_plot(self, user_column: str = '用户ID',
                          amount_column: str = '销售金额',
                          title: str = '用户价值分布',
                          figsize: Tuple[int, int] = (10, 8)) -> plt.Figure:
        
        if self.df is None:
            raise ValueError("需要DataFrame来绘制用户分布图")
        
        user_spending = self.df.groupby(user_column)[amount_column].sum()
        
        bins = [0, 100, 500, 1000, 5000, float('inf')]
        labels = ['低价值\n(<100)', '中低价值\n(100-500)', '中价值\n(500-1000)', 
                  '中高价值\n(1000-5000)', '高价值\n(>5000)']
        segments = pd.cut(user_spending, bins=bins, labels=labels)
        segment_counts = segments.value_counts()
        
        self._setup_figure(figsize)
        
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
        explode = [0.02] * len(segment_counts)
        
        wedges, texts, autotexts = self.ax.pie(
            segment_counts, labels=segment_counts.index, autopct='%1.1f%%',
            explode=explode, colors=colors, startangle=90,
            wedgeprops=dict(width=0.7, edgecolor='white')
        )
        
        self.ax.set_title(title, fontsize=14, fontweight='bold', pad=15, fontname=CHINESE_FONT)
        
        for text in texts:
            text.set_fontsize(10)
            text.set_fontname(CHINESE_FONT)
        for autotext in autotexts:
            autotext.set_fontsize(10)
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        return self.fig
    
    def create_dashboard(self, figsize: Tuple[int, int] = (16, 12)) -> plt.Figure:
        
        if self.df is None:
            raise ValueError("需要DataFrame来创建仪表板")
        
        self.fig = plt.figure(figsize=figsize)
        self.fig.suptitle('电商销售数据仪表板', fontsize=18, fontweight='bold', y=0.98, fontname=CHINESE_FONT)
        
        gs = self.fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
        
        ax1 = self.fig.add_subplot(gs[0, :2])
        df_monthly = self.df.set_index('购买时间').resample('M')['销售金额'].sum()
        ax1.plot(df_monthly.index, df_monthly.values, marker='o', linewidth=2, color='#2E86AB')
        ax1.fill_between(df_monthly.index, df_monthly.values, alpha=0.3)
        ax1.set_title('月度销售趋势', fontsize=12, fontweight='bold', fontname=CHINESE_FONT)
        ax1.set_xlabel('')
        ax1.grid(True, alpha=0.3)
        
        ax2 = self.fig.add_subplot(gs[0, 2])
        category_sales = self.df.groupby('产品类别')['销售金额'].sum().sort_values(ascending=False).head(5)
        ax2.pie(category_sales, labels=category_sales.index, autopct='%1.1f%%', 
               colors=plt.cm.Set3(np.linspace(0, 1, 5)))
        ax2.set_title('TOP5产品类别', fontsize=12, fontweight='bold', fontname=CHINESE_FONT)
        
        ax3 = self.fig.add_subplot(gs[1, :2])
        regional_sales = self.df.groupby('地区')['销售金额'].sum().sort_values(ascending=True).tail(10)
        ax3.barh(range(len(regional_sales)), regional_sales.values, 
                color=plt.cm.coolwarm(np.linspace(0, 1, 10)))
        ax3.set_yticks(range(len(regional_sales)))
        ax3.set_yticklabels(regional_sales.index)
        ax3.set_title('TOP10地区销售', fontsize=12, fontweight='bold', fontname=CHINESE_FONT)
        ax3.grid(True, alpha=0.3, axis='x')
        
        ax4 = self.fig.add_subplot(gs[1, 2])
        self.df['销售金额'].hist(bins=30, ax=ax4, color='#96CEB4', alpha=0.7, edgecolor='white')
        ax4.axvline(self.df['销售金额'].mean(), color='red', linestyle='--', linewidth=2)
        ax4.set_title('订单金额分布', fontsize=12, fontweight='bold', fontname=CHINESE_FONT)
        ax4.grid(True, alpha=0.3)
        
        ax5 = self.fig.add_subplot(gs[2, :2])
        category_region = self.df.pivot_table(index='产品类别', columns='地区', 
                                              values='销售金额', aggfunc='sum').fillna(0)
        im = ax5.imshow(category_region.values, cmap='YlOrRd', aspect='auto')
        ax5.set_xticks(range(len(category_region.columns)))
        ax5.set_yticks(range(len(category_region.index)))
        ax5.set_xticklabels(category_region.columns, rotation=45, ha='right', fontsize=8)
        ax5.set_yticklabels(category_region.index, fontsize=8)
        ax5.set_title('产品类别-地区销售热力图', fontsize=12, fontweight='bold', fontname=CHINESE_FONT)
        plt.colorbar(im, ax=ax5)
        
        ax6 = self.fig.add_subplot(gs[2, 2])
        status_counts = self.df['订单状态'].value_counts()
        ax6.pie(status_counts, labels=status_counts.index, autopct='%1.1f%%',
               colors=plt.cm.Pastel1(np.linspace(0, 1, len(status_counts))))
        ax6.set_title('订单状态分布', fontsize=12, fontweight='bold', fontname=CHINESE_FONT)
        
        return self.fig
