import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from typing import Dict, List

class ChartDisplay(ttk.Frame):
    """图表展示组件（支持单图/左右对比/上下对比模式）"""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, padding="10", **kwargs)
        self.display_mode = "single"  # 默认单图模式：single/compare_horizontal/compare_vertical
        self.fig = None
        self.ax = None
        self.ax1 = None  # 左/上图
        self.ax2 = None  # 右/下图
        self.canvas = None
        self._init_chart()
    
    def set_display_mode(self, mode: str):
        """设置显示模式：
        - single: 单图展示
        - compare_horizontal: 左右对比（水平）
        - compare_vertical: 上下对比（垂直）
        """
        valid_modes = ["single", "compare_horizontal", "compare_vertical"]
        if mode in valid_modes and mode != self.display_mode:
            self.display_mode = mode
            self._init_chart()  # 重新初始化图表
    
    def _init_chart(self):
        """初始化Matplotlib图表（根据模式创建不同布局）"""
        # 清理原有图表
        if self.canvas:
            self.canvas.get_tk_widget().destroy()
        
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 根据显示模式创建图表
        if self.display_mode == "single":
            # 单图模式
            self.fig, self.ax = plt.subplots(figsize=(12, 6), dpi=100)
            self.ax1 = None
            self.ax2 = None
        elif self.display_mode == "compare_horizontal":
            # 左右对比（水平）
            self.fig, (self.ax1, self.ax2) = plt.subplots(1, 2, figsize=(18, 6), dpi=100)
            self.ax = None
        else:
            # 上下对比（垂直）
            self.fig, (self.ax1, self.ax2) = plt.subplots(2, 1, figsize=(12, 10), dpi=100)
            self.ax = None
        
        # 创建画布
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=1)
        
        # 初始样式设置
        self._init_chart_styles()
    
    def _init_chart_styles(self):
        """初始化不同模式下的图表基础样式"""
        if self.display_mode == "single":
            self.ax.set_xlabel("匹配次数（第N次提取）", fontsize=12)
            self.ax.set_ylabel("提取的数值（整数/小数）", fontsize=12)
            self.ax.set_title("日志数值提取结果对比（X=匹配次数，Y=提取数值）", fontsize=14, fontweight="bold")
            self.ax.grid(True, alpha=0.3)
        else:
            # 左右/上下对比模式的基础样式
            self.ax1.set_xlabel("匹配次数（第N次提取）", fontsize=12)
            self.ax1.set_ylabel("提取的数值（整数/小数）", fontsize=12)
            self.ax1.grid(True, alpha=0.3)
            
            self.ax2.set_xlabel("匹配次数（第N次提取）", fontsize=12)
            self.ax2.set_ylabel("提取的数值（整数/小数）", fontsize=12)
            self.ax2.grid(True, alpha=0.3)
            
            if self.display_mode == "compare_horizontal":
                self.ax1.set_title("左侧图表 - 数值提取结果", fontsize=14, fontweight="bold")
                self.ax2.set_title("右侧图表 - 数值提取结果", fontsize=14, fontweight="bold")
            else:
                self.ax1.set_title("上方图表 - 数值提取结果", fontsize=14, fontweight="bold")
                self.ax2.set_title("下方图表 - 数值提取结果", fontsize=14, fontweight="bold")
    
    def update_chart(self, results: Dict[str, List[float]]):
        """根据解析结果更新图表"""
        # 定义颜色和标记
        colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", 
                  "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf"]
        markers = ["o", "s", "^", "D", "v", "<", ">", "p", "*", "h"]
        
        if self.display_mode == "single":
            # 单图模式更新
            self._update_single_chart(results, colors, markers)
        else:
            # 左右/上下对比模式更新
            self._update_compare_chart(results, colors, markers)
        
        # 调整布局并刷新画布
        plt.tight_layout()
        self.canvas.draw()
    
    def _update_single_chart(self, results: Dict[str, List[float]], colors: list, markers: list):
        """更新单图模式"""
        self.ax.clear()
        
        max_match_count = 0
        all_values = []
        
        for idx, (cond_name, values) in enumerate(results.items()):
            if values:
                x_data = list(range(1, len(values) + 1))
                y_data = values
                all_values.extend(values)
                
                # 绘制折线和散点
                self.ax.plot(
                    x_data, y_data,
                    label=cond_name,
                    color=colors[idx % len(colors)],
                    linewidth=2,
                    alpha=0.7,
                    zorder=1
                )
                self.ax.scatter(
                    x_data, y_data,
                    color=colors[idx % len(colors)],
                    marker=markers[idx % len(markers)],
                    s=50,
                    alpha=0.9,
                    zorder=2
                )
                
                if len(x_data) > max_match_count:
                    max_match_count = len(x_data)
        
        # 样式和坐标轴设置
        self.ax.set_xlabel("匹配次数（第N次提取）", fontsize=12)
        self.ax.set_ylabel("提取的数值（整数/小数）", fontsize=12)
        self.ax.set_title("日志数值提取结果对比（X=匹配次数，Y=提取数值）", fontsize=14, fontweight="bold")
        
        # 调整坐标轴范围
        self.ax.set_xlim(0, max_match_count * 1.05 if max_match_count > 0 else 10)
        if all_values:
            min_val, max_val = min(all_values), max(all_values)
            val_range = max_val - min_val if (max_val - min_val) != 0 else 1
            self.ax.set_ylim(min_val - val_range * 0.05, max_val + val_range * 0.05)
        else:
            self.ax.set_ylim(0, 100)
        
        self.ax.grid(True, alpha=0.3)
        self.ax.legend(bbox_to_anchor=(1.05, 1), loc="upper left", fontsize=10)
    
    def _update_compare_chart(self, results: Dict[str, List[float]], colors: list, markers: list):
        """更新对比模式图表（左右/上下）"""
        # 清空子图
        self.ax1.clear()
        self.ax2.clear()
        
        # 将条件列表分成两部分
        cond_list = list(results.items())
        mid_idx = len(cond_list) // 2
        part1_conds = cond_list[:mid_idx]
        part2_conds = cond_list[mid_idx:]
        
        # 更新第一个子图（左/上）
        self._update_subchart(self.ax1, part1_conds, colors, markers, 0)
        # 更新第二个子图（右/下）
        self._update_subchart(self.ax2, part2_conds, colors, markers, mid_idx)
        
        # 重新设置子图标题和样式
        if self.display_mode == "compare_horizontal":
            self.ax1.set_title("左侧图表 - 数值提取结果", fontsize=14, fontweight="bold")
            self.ax2.set_title("右侧图表 - 数值提取结果", fontsize=14, fontweight="bold")
        else:
            self.ax1.set_title("上方图表 - 数值提取结果", fontsize=14, fontweight="bold")
            self.ax2.set_title("下方图表 - 数值提取结果", fontsize=14, fontweight="bold")
        
        self.ax1.grid(True, alpha=0.3)
        self.ax2.grid(True, alpha=0.3)
    
    def _update_subchart(self, ax, conds: list, colors: list, markers: list, start_idx: int):
        """更新单个子图"""
        max_match_count = 0
        all_values = []
        
        for idx, (cond_name, values) in enumerate(conds):
            if values:
                x_data = list(range(1, len(values) + 1))
                y_data = values
                all_values.extend(values)
                
                # 绘制折线和散点
                color_idx = (start_idx + idx) % len(colors)
                marker_idx = (start_idx + idx) % len(markers)
                
                ax.plot(
                    x_data, y_data,
                    label=cond_name,
                    color=colors[color_idx],
                    linewidth=2,
                    alpha=0.7,
                    zorder=1
                )
                ax.scatter(
                    x_data, y_data,
                    color=colors[color_idx],
                    marker=markers[marker_idx],
                    s=50,
                    alpha=0.9,
                    zorder=2
                )
                
                if len(x_data) > max_match_count:
                    max_match_count = len(x_data)
        
        # 坐标轴设置
        ax.set_xlabel("匹配次数（第N次提取）", fontsize=12)
        ax.set_ylabel("提取的数值（整数/小数）", fontsize=12)
        ax.set_xlim(0, max_match_count * 1.05 if max_match_count > 0 else 10)
        
        if all_values:
            min_val, max_val = min(all_values), max(all_values)
            val_range = max_val - min_val if (max_val - min_val) != 0 else 1
            ax.set_ylim(min_val - val_range * 0.05, max_val + val_range * 0.05)
        else:
            ax.set_ylim(0, 100)
        
        # 图例
        ax.legend(bbox_to_anchor=(1.05, 1), loc="upper left", fontsize=10)