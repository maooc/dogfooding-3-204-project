import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
from typing import Optional, List, Tuple, Dict, Any
from matplotlib import font_manager
import os


def _setup_chinese_font():
    system_fonts = [
        '/System/Library/Fonts/PingFang.ttc',
        '/System/Library/Fonts/STHeiti Light.ttc',
        '/System/Library/Fonts/STHeiti Medium.ttc',
        '/Library/Fonts/Arial Unicode.ttf',
    ]

    for font_path in system_fonts:
        if os.path.exists(font_path):
            try:
                font_manager.fontManager.addfont(font_path)
            except:
                pass

    chinese_fonts = [
        'PingFang SC',
        'PingFang HK',
        'STHeiti',
        'Heiti TC',
        'Lantinghei SC',
        'SimHei',
        'Microsoft YaHei',
        'Arial Unicode MS',
    ]

    available_fonts = [f.name for f in font_manager.fontManager.ttflist]
    for font in chinese_fonts:
        if font in available_fonts:
            matplotlib.rcParams['font.sans-serif'] = [font] + matplotlib.rcParams['font.sans-serif']
            break

    matplotlib.rcParams['font.family'] = 'sans-serif'
    matplotlib.rcParams['axes.unicode_minus'] = False
    matplotlib.rcParams['figure.dpi'] = 100


class SalesVisualizer:
    def __init__(self, df: Optional[pd.DataFrame] = None, output_dir: str = 'output'):
        _setup_chinese_font()
        self.data: Optional[pd.DataFrame] = df.copy() if df is not None else None
        self.output_dir = output_dir
        self.colors = [
            '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
            '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf'
        ]

    def set_data(self, df: pd.DataFrame) -> None:
        self.data = df.copy()

    def _setup_figure(self, figsize: Tuple[int, int] = (12, 6)) -> Tuple[plt.Figure, plt.Axes]:
        fig, ax = plt.subplots(figsize=figsize)
        return fig, ax

    def _save_or_show(self, fig: plt.Figure, filename: Optional[str] = None, show: bool = True) -> None:
        if filename:
            filepath = f'{self.output_dir}/{filename}'
            fig.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white')
            print(f"图表已保存至: {filepath}")
        if show:
            plt.show()
        plt.close(fig)

    def line_chart(self, x: str, y: str, title: str = '折线图',
                   xlabel: Optional[str] = None, ylabel: Optional[str] = None,
                   figsize: Tuple[int, int] = (12, 6),
                   filename: Optional[str] = None, show: bool = True) -> None:
        if self.data is None:
            raise ValueError("请先设置数据")

        fig, ax = self._setup_figure(figsize)
        ax.plot(self.data[x], self.data[y], color=self.colors[0], marker='o', linewidth=2, markersize=4)
        
        ax.set_title(title, fontsize=14, pad=20, fontweight='bold')
        ax.set_xlabel(xlabel if xlabel else x, fontsize=12)
        ax.set_ylabel(ylabel if ylabel else y, fontsize=12)
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        
        self._save_or_show(fig, filename, show)

    def bar_chart(self, x: str, y: str, title: str = '柱状图',
                  xlabel: Optional[str] = None, ylabel: Optional[str] = None,
                  horizontal: bool = False, figsize: Tuple[int, int] = (12, 6),
                  filename: Optional[str] = None, show: bool = True) -> None:
        if self.data is None:
            raise ValueError("请先设置数据")

        fig, ax = self._setup_figure(figsize)
        
        if horizontal:
            bars = ax.barh(self.data[x], self.data[y], color=self.colors[:len(self.data)])
            ax.set_xlabel(ylabel if ylabel else y, fontsize=12)
            ax.set_ylabel(xlabel if xlabel else x, fontsize=12)
        else:
            bars = ax.bar(self.data[x], self.data[y], color=self.colors[:len(self.data)])
            ax.set_xlabel(xlabel if xlabel else x, fontsize=12)
            ax.set_ylabel(ylabel if ylabel else y, fontsize=12)
            plt.xticks(rotation=45)
        
        ax.set_title(title, fontsize=14, pad=20, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='y' if not horizontal else 'x')
        
        for bar in bars:
            if horizontal:
                width = bar.get_width()
                ax.text(width, bar.get_y() + bar.get_height()/2,
                        f'{width:.1f}', ha='left', va='center')
            else:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2, height,
                        f'{height:.1f}', ha='center', va='bottom')
        
        self._save_or_show(fig, filename, show)

    def pie_chart(self, values: str, labels: str, title: str = '饼图',
                  figsize: Tuple[int, int] = (10, 8),
                  filename: Optional[str] = None, show: bool = True) -> None:
        if self.data is None:
            raise ValueError("请先设置数据")

        fig, ax = self._setup_figure(figsize)
        
        wedges, texts, autotexts = ax.pie(
            self.data[values],
            labels=self.data[labels],
            colors=self.colors,
            autopct='%1.1f%%',
            startangle=90,
            shadow=False
        )
        
        ax.set_title(title, fontsize=14, pad=20, fontweight='bold')
        plt.setp(autotexts, size=10, weight='bold', color='white')
        
        self._save_or_show(fig, filename, show)

    def scatter_plot(self, x: str, y: str, title: str = '散点图',
                     xlabel: Optional[str] = None, ylabel: Optional[str] = None,
                     c: Optional[str] = None, figsize: Tuple[int, int] = (10, 8),
                     filename: Optional[str] = None, show: bool = True) -> None:
        if self.data is None:
            raise ValueError("请先设置数据")

        fig, ax = self._setup_figure(figsize)
        
        scatter = ax.scatter(
            self.data[x],
            self.data[y],
            alpha=0.6,
            c=self.data[c] if c else self.colors[0],
            cmap='viridis' if c else None,
            s=50
        )
        
        ax.set_title(title, fontsize=14, pad=20, fontweight='bold')
        ax.set_xlabel(xlabel if xlabel else x, fontsize=12)
        ax.set_ylabel(ylabel if ylabel else y, fontsize=12)
        ax.grid(True, alpha=0.3)
        
        if c:
            plt.colorbar(scatter, label=c)
        
        self._save_or_show(fig, filename, show)

    def heatmap(self, corr_matrix: pd.DataFrame, title: str = '相关性热力图',
                figsize: Tuple[int, int] = (10, 8),
                filename: Optional[str] = None, show: bool = True) -> None:
        fig, ax = self._setup_figure(figsize)
        
        im = ax.imshow(corr_matrix, cmap='RdBu_r', vmin=-1, vmax=1)
        
        ax.set_xticks(np.arange(len(corr_matrix.columns)))
        ax.set_yticks(np.arange(len(corr_matrix.index)))
        ax.set_xticklabels(corr_matrix.columns, fontsize=10)
        ax.set_yticklabels(corr_matrix.index, fontsize=10)
        
        plt.setp(ax.get_xticklabels(), rotation=45, ha='right', rotation_mode='anchor')
        
        for i in range(len(corr_matrix.index)):
            for j in range(len(corr_matrix.columns)):
                ax.text(j, i, f'{corr_matrix.iloc[i, j]:.2f}',
                        ha='center', va='center', color='white', fontweight='bold')
        
        ax.set_title(title, fontsize=14, pad=20, fontweight='bold')
        plt.colorbar(im, ax=ax)
        
        self._save_or_show(fig, filename, show)

    def box_plot(self, columns: List[str], title: str = '箱线图',
                 figsize: Tuple[int, int] = (12, 6),
                 filename: Optional[str] = None, show: bool = True) -> None:
        if self.data is None:
            raise ValueError("请先设置数据")

        fig, ax = self._setup_figure(figsize)
        
        box = ax.boxplot(
            [self.data[col].dropna() for col in columns],
            patch_artist=True,
            labels=columns
        )
        
        for patch, color in zip(box['boxes'], self.colors[:len(columns)]):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)
        
        ax.set_title(title, fontsize=14, pad=20, fontweight='bold')
        ax.set_ylabel('数值', fontsize=12)
        ax.grid(True, alpha=0.3, axis='y')
        
        self._save_or_show(fig, filename, show)

    def violin_plot(self, columns: List[str], title: str = '小提琴图',
                    figsize: Tuple[int, int] = (12, 6),
                    filename: Optional[str] = None, show: bool = True) -> None:
        if self.data is None:
            raise ValueError("请先设置数据")

        fig, ax = self._setup_figure(figsize)
        
        violin = ax.violinplot(
            [self.data[col].dropna() for col in columns],
            showmeans=True,
            showmedians=True
        )
        
        for i, pc in enumerate(violin['bodies']):
            pc.set_facecolor(self.colors[i % len(self.colors)])
            pc.set_alpha(0.7)
        
        ax.set_xticks(np.arange(1, len(columns) + 1))
        ax.set_xticklabels(columns)
        ax.set_title(title, fontsize=14, pad=20, fontweight='bold')
        ax.set_ylabel('数值', fontsize=12)
        ax.grid(True, alpha=0.3, axis='y')
        
        self._save_or_show(fig, filename, show)

    def multi_subplot(self, plot_configs: List[Dict[str, Any]],
                      figsize: Tuple[int, int] = (16, 12),
                      cols: int = 2,
                      title: str = '多子图布局',
                      filename: Optional[str] = None, show: bool = True) -> None:
        if self.data is None:
            raise ValueError("请先设置数据")

        rows = (len(plot_configs) + cols - 1) // cols
        fig, axes = plt.subplots(rows, cols, figsize=figsize)
        axes = axes.flatten() if rows * cols > 1 else [axes]
        
        for i, config in enumerate(plot_configs):
            if i >= len(axes):
                break
            ax = axes[i]
            plot_type = config.get('type', 'line')
            plot_title = config.get('title', '')
            
            if plot_type == 'line':
                ax.plot(self.data[config['x']], self.data[config['y']])
            elif plot_type == 'bar':
                ax.bar(self.data[config['x']], self.data[config['y']])
            elif plot_type == 'scatter':
                ax.scatter(self.data[config['x']], self.data[config['y']], alpha=0.6)
            
            ax.set_title(plot_title, fontsize=12, fontweight='bold')
            ax.grid(True, alpha=0.3)
            plt.setp(ax.get_xticklabels(), rotation=45)
        
        for j in range(i + 1, len(axes)):
            axes[j].set_visible(False)
        
        fig.suptitle(title, fontsize=16, y=0.95, fontweight='bold')
        plt.tight_layout()
        
        self._save_or_show(fig, filename, show)

    def sales_trend(self, date_col: str, value_col: str, freq: str = 'M',
                    title: str = '销售趋势图',
                    figsize: Tuple[int, int] = (14, 6),
                    filename: Optional[str] = None, show: bool = True) -> None:
        if self.data is None:
            raise ValueError("请先设置数据")

        data = self.data.copy()
        data[date_col] = pd.to_datetime(data[date_col])
        trend_data = data.set_index(date_col)[value_col].resample(freq).sum()
        
        fig, ax = self._setup_figure(figsize)
        ax.plot(trend_data.index, trend_data.values, color=self.colors[0], 
                marker='o', linewidth=3, markersize=6)
        
        ax.set_title(title, fontsize=14, pad=20, fontweight='bold')
        ax.set_xlabel('时间', fontsize=12)
        ax.set_ylabel('销售额', fontsize=12)
        ax.grid(True, alpha=0.3)
        
        for x, y in zip(trend_data.index, trend_data.values):
            ax.text(x, y * 1.02, f'{y/1000:.1f}k', ha='center', fontsize=9)
        
        self._save_or_show(fig, filename, show)
