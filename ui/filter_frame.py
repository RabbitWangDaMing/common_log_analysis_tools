import tkinter as tk
from tkinter import ttk
from core.filter_manager import FilterManager, FilterCondition
from typing import List, Dict

class FilterFrame(ttk.LabelFrame):
    """筛选条件组件（新增包含字符筛选）"""
    def __init__(self, parent, filter_manager: FilterManager, **kwargs):
        super().__init__(parent, text="筛选条件（包含字符筛选 + 数值提取）", padding="10", **kwargs)
        self.filter_manager = filter_manager
        self.condition_widgets: Dict[int, ttk.Frame] = {}  # 存储每个条件的UI组件
        self._init_ui()
    
    def _init_ui(self):
        """初始化界面"""
        # 对比数量设置
        compare_frame = ttk.Frame(self)
        compare_frame.grid(row=0, column=0, columnspan=8, sticky=tk.W+tk.E, pady=5)
        
        ttk.Label(compare_frame, text="同时对比的筛选条件数量:").grid(row=0, column=0, padx=5)
        self.compare_count = tk.IntVar(value=1)
        self.compare_spinbox = ttk.Spinbox(
            compare_frame, from_=1, to=10, textvariable=self.compare_count, width=10
        )
        self.compare_spinbox.grid(row=0, column=1, padx=5)
        ttk.Button(compare_frame, text="应用", command=self.update_conditions).grid(row=0, column=2, padx=5)
        
        # 筛选条件区域（从第1行开始）
        self.conditions_container = ttk.Frame(self)
        self.conditions_container.grid(row=1, column=0, columnspan=8, sticky=tk.W+tk.E, pady=5)
        
        # 先创建添加按钮（避免调用add_condition时找不到）
        self.add_btn = ttk.Button(self, text="添加筛选条件", command=self.add_condition)
        self.add_btn.grid(row=100, column=0, columnspan=8, pady=5)
        
        # 最后初始化条件（此时add_btn已存在）
        self.add_condition()
    
    def _create_condition_widget(self, condition: FilterCondition) -> ttk.Frame:
        """创建单个筛选条件的UI组件（新增包含字符输入框）"""
        frame = ttk.Frame(self.conditions_container, padding="5", relief=tk.RAISED, borderwidth=1)
        frame.grid(row=condition.id, column=0, columnspan=8, sticky=tk.W+tk.E, pady=3)
        
        # 条件名称
        ttk.Label(frame, text=f"{condition.name}", font=("Arial", 10, "bold")).grid(
            row=0, column=0, padx=10, pady=5, sticky=tk.W
        )
        
        # 包含字符输入框（可选，支持多个字符用逗号分隔）
        ttk.Label(frame, text="包含字符（可选）:").grid(row=0, column=1, padx=5, pady=5, sticky=tk.E)
        contain_entry = tk.Entry(frame, width=20, font=("Arial", 10))
        contain_entry.grid(row=0, column=2, padx=5, pady=5)
        contain_entry.insert(0, condition.contain_char)
        ttk.Label(frame, text="（多字符用逗号分隔）", font=("Arial", 8, "italic")).grid(
            row=0, column=3, padx=2, pady=5, sticky=tk.W
        )
        
        # 起始字符输入框（必填）
        ttk.Label(frame, text="起始字符:").grid(row=0, column=4, padx=5, pady=5, sticky=tk.E)
        start_entry = tk.Entry(frame, width=25, font=("Arial", 10),
                              highlightbackground="red", highlightthickness=1, highlightcolor="red")
        start_entry.grid(row=0, column=5, padx=5, pady=5)
        start_entry.insert(0, condition.start_char)
        
        # 结束字符输入框（必填）
        ttk.Label(frame, text="结束字符:").grid(row=0, column=6, padx=5, pady=5, sticky=tk.E)
        end_entry = tk.Entry(frame, width=20, font=("Arial", 10),
                            highlightbackground="red", highlightthickness=1, highlightcolor="red")
        end_entry.grid(row=0, column=7, padx=5, pady=5)
        end_entry.insert(0, condition.end_char)
        
        # 移除按钮
        remove_btn = ttk.Button(
            frame, text="移除", command=lambda cid=condition.id: self.remove_condition(cid)
        )
        remove_btn.grid(row=0, column=8, padx=10, pady=5)
        
        # 存储组件引用
        frame.contain_entry = contain_entry
        frame.start_entry = start_entry
        frame.end_entry = end_entry
        
        return frame
    
    def add_condition(self):
        """添加一个筛选条件"""
        condition = self.filter_manager.add_condition()
        frame = self._create_condition_widget(condition)
        self.condition_widgets[condition.id] = frame
        self._update_add_btn_position()
    
    def remove_condition(self, condition_id: int):
        """移除指定ID的筛选条件"""
        # 从UI中移除
        if condition_id in self.condition_widgets:
            self.condition_widgets[condition_id].destroy()
            del self.condition_widgets[condition_id]
        
        # 从管理器中移除
        self.filter_manager.remove_condition(condition_id)
        
        # 重新布局剩余条件
        for idx, cond in enumerate(self.filter_manager.conditions):
            frame = self.condition_widgets[cond.id]
            frame.grid(row=idx, column=0, columnspan=8, sticky=tk.W+tk.E, pady=3)
        
        self._update_add_btn_position()
    
    def update_conditions(self):
        """根据对比数量更新筛选条件"""
        target_count = self.compare_count.get()
        current_count = len(self.filter_manager.conditions)
        
        if target_count > current_count:
            # 添加缺少的条件
            for _ in range(target_count - current_count):
                self.add_condition()
        elif target_count < current_count:
            # 移除多余的条件
            for i in range(current_count - 1, target_count - 1, -1):
                cond = self.filter_manager.conditions[i]
                self.remove_condition(cond.id)
    
    def _update_add_btn_position(self):
        """更新添加按钮的位置（始终在最后一个条件下方）"""
        current_count = len(self.filter_manager.conditions)
        self.add_btn.grid(row=current_count + 1, column=0, columnspan=8, pady=5)
    
    def get_conditions(self) -> List[FilterCondition]:
        """获取所有筛选条件（包含输入值）"""
        conditions = []
        for cond_id, frame in self.condition_widgets.items():
            condition = next(
                cond for cond in self.filter_manager.conditions if cond.id == cond_id
            )
            # 更新输入值
            condition.contain_char = frame.contain_entry.get().strip()
            condition.start_char = frame.start_entry.get().strip()
            condition.end_char = frame.end_entry.get().strip()
            conditions.append(condition)
        return conditions