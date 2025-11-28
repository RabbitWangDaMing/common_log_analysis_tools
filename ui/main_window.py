import tkinter as tk
from tkinter import ttk, messagebox
from typing import List
# 导入新的图表窗口类
from ui.chart_window import ChartWindow
from ui.path_selector import PathSelector
from ui.filter_frame import FilterFrame
from core.filter_manager import FilterManager
from core.log_parser import LogParser

class MainWindow(tk.Tk):
    """主窗口（仅包含筛选和控制功能）"""
    def __init__(self):
        super().__init__()
        self.title("日志数值提取与可视化工具（支持包含字符筛选）")
        self.geometry("1200x600")  # 缩小主窗口尺寸
        
        # 初始化核心组件
        self.filter_manager = FilterManager()
        self.chart_window = None  # 图表窗口引用
        self._init_ui()
    
    def _init_ui(self):
        """初始化主界面布局"""
        # 主框架
        self.main_frame = ttk.Frame(self, padding="10")
        self.main_frame.grid(row=0, column=0, sticky=tk.W+tk.E+tk.N+tk.S)
        
        # 配置网格权重
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        self.main_frame.columnconfigure(0, weight=1)
        
        # 1. 路径选择组件
        self.path_selector = PathSelector(self.main_frame)
        self.path_selector.grid(row=0, column=0, sticky=tk.W+tk.E, pady=5)
        
        # 2. 筛选条件组件
        self.filter_frame = FilterFrame(self.main_frame, self.filter_manager)
        self.filter_frame.grid(row=1, column=0, sticky=tk.W+tk.E+tk.N+tk.S, pady=5)
        self.main_frame.rowconfigure(1, weight=1)
        
        # 3. 图表显示模式选择
        self.mode_frame = ttk.LabelFrame(self.main_frame, text="图表显示模式（最多支持3个条件的对比图）", padding="10")
        self.mode_frame.grid(row=2, column=0, sticky=tk.W+tk.E, pady=5)
        
        self.display_mode_var = tk.StringVar(value="single")
        
        # 单图选项
        self.single_radio = ttk.Radiobutton(
            self.mode_frame, text="单图展示（所有条件画在一张图）",
            variable=self.display_mode_var, value="single"
        )
        self.single_radio.pack(side=tk.LEFT, padx=20)
        
        # 左右对比选项
        self.horizontal_radio = ttk.Radiobutton(
            self.mode_frame, text="左右对比图（水平布局）",
            variable=self.display_mode_var, value="compare_horizontal"
        )
        self.horizontal_radio.pack(side=tk.LEFT, padx=20)
        
        # 上下对比选项
        self.vertical_radio = ttk.Radiobutton(
            self.mode_frame, text="上下对比图（垂直布局）",
            variable=self.display_mode_var, value="compare_vertical"
        )
        self.vertical_radio.pack(side=tk.LEFT, padx=20)
        
        # 4. 分析按钮
        self.analyze_btn = ttk.Button(
            self.main_frame, text="开始提取并绘图", command=self.analyze_logs, style="Accent.TButton"
        )
        self.analyze_btn.grid(row=3, column=0, pady=20)
        
        # 设置按钮样式
        self.style = ttk.Style()
        self.style.configure("Accent.TButton", font=("Arial", 12, "bold"), padding=10)
    
    def analyze_logs(self):
        """执行日志数值提取流程并弹出图表窗口"""
        try:
            # 1. 获取输入数据
            file_paths = self.path_selector.get_selected_paths()
            conditions = self.filter_frame.get_conditions()
            valid_conditions = self.filter_manager.get_valid_conditions()
            
            # 2. 验证输入
            if not file_paths:
                raise ValueError("请先选择日志文件路径！")
            if not valid_conditions:
                raise ValueError("请至少设置一个有效的筛选条件（起始字符和结束字符都不能为空）！")
            
            # 3. 检查条件数量，超过3个强制使用单图模式
            cond_count = len(valid_conditions)
            selected_mode = self.display_mode_var.get()
            final_mode = selected_mode
            
            if cond_count > 3:
                final_mode = "single"
                # 给出提示信息
                messagebox.showinfo(
                    "提示", 
                    f"当前筛选条件数量为 {cond_count} 个（超过3个），\n系统将使用单图模式展示所有结果！"
                )
            
            # 4. 解析日志（提取数值）
            parser = LogParser(file_paths)
            results = parser.parse(valid_conditions)
            
            # 5. 关闭已存在的图表窗口
            if self.chart_window and tk.Toplevel.winfo_exists(self.chart_window):
                self.chart_window.destroy()
            
            # 6. 创建新的图表窗口
            self.chart_window = ChartWindow(self, title="日志数值提取结果图表")
            self.chart_window.set_display_mode(final_mode)
            self.chart_window.update_chart(results)
            
            # 7. 显示统计信息
            self.show_statistics(results)
        
        except Exception as e:
            messagebox.showerror("错误", str(e))
    
    def show_statistics(self, results: dict):
        """显示数值提取统计信息"""
        stats_text = "📊 数值提取结果统计：\n"
        for cond_name, values in results.items():
            # 提取条件的详细信息
            cond = next(c for c in self.filter_manager.conditions if c.name == cond_name)
            contain_info = f"包含字符='{cond.contain_char}'" if cond.contain_char.strip() else "无包含字符筛选"
            stats_text += f"\n{cond_name}（{contain_info}，起始='{cond.start_char}'，结束='{cond.end_char}'）:\n"
            stats_text += f"  - 提取次数：{len(values)} 次\n"
            stats_text += f"  - 数值列表：{', '.join(map(str, values[:10]))}{'...' if len(values) > 10 else ''}\n"
            if values:
                stats_text += f"  - 平均值：{sum(values)/len(values):.2f}\n"
                stats_text += f"  - 最大值：{max(values)}\n"
                stats_text += f"  - 最小值：{min(values)}\n"
        
        messagebox.showinfo("提取完成", stats_text)