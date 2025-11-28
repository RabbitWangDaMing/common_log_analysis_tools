import tkinter as tk
from tkinter import ttk, filedialog
from typing import List

class PathSelector(ttk.LabelFrame):
    """路径选择组件"""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, text="路径选择", padding="10", **kwargs)
        self.selected_paths: List[str] = []
        self._init_ui()
    
    def _init_ui(self):
        """初始化界面"""
        # 按钮区域
        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=0, column=0, columnspan=3, sticky=tk.W+tk.E, padx=5)
        
        ttk.Button(btn_frame, text="添加路径", command=self.add_path).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="移除选中", command=self.remove_path).grid(row=0, column=1, padx=5)
        ttk.Button(btn_frame, text="清空路径", command=self.clear_paths).grid(row=0, column=2, padx=5)
        
        # 路径列表框
        self.path_listbox = tk.Listbox(self, width=100, height=3, font=("Arial", 10))
        self.path_listbox.grid(row=1, column=0, columnspan=3, padx=5, pady=5, sticky=tk.W+tk.E)
    
    def add_path(self):
        """添加日志文件路径"""
        path = filedialog.askopenfilename(
            title="选择日志文件",
            filetypes=(("日志文件", "*.log *.txt"), ("所有文件", "*.*"))
        )
        if path and path not in self.selected_paths:
            self.selected_paths.append(path)
            self.path_listbox.insert(tk.END, path)
    
    def remove_path(self):
        """移除选中的路径"""
        selected_indices = self.path_listbox.curselection()
        for idx in reversed(selected_indices):
            self.path_listbox.delete(idx)
            del self.selected_paths[idx]
    
    def clear_paths(self):
        """清空所有路径"""
        self.path_listbox.delete(0, tk.END)
        self.selected_paths.clear()
    
    def get_selected_paths(self) -> List[str]:
        """获取选中的路径列表"""
        return self.selected_paths.copy()