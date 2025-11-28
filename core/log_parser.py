import os
from typing import List, Dict
from core.filter_manager import FilterCondition
from utils.common import extract_value_between_chars

class LogParser:
    """日志解析器（支持包含字符筛选）"""
    def __init__(self, file_paths: List[str]):
        self.file_paths = file_paths
        self.results: Dict[str, List[float]] = {}  # key: 条件名称, value: 提取的数值列表
    
    def parse(self, conditions: List[FilterCondition]) -> Dict[str, List[float]]:
        """解析日志文件，提取数值并返回结果"""
        # 初始化结果字典
        self.results = {cond.name: [] for cond in conditions}
        
        # 解析每个文件
        for file_path in self.file_paths:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"文件不存在: {file_path}")
            
            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        # 检查该行是否符合条件（包含字符筛选 + 数值提取）
                        for cond in conditions:
                            contain_char = cond.contain_char.strip()
                            start_char = cond.start_char.strip()
                            end_char = cond.end_char.strip()
                            
                            # 提取数值（包含字符筛选已在函数内部处理）
                            value = extract_value_between_chars(line, contain_char, start_char, end_char)
                            if value is not None:
                                self.results[cond.name].append(value)
            except Exception as e:
                raise RuntimeError(f"读取文件 {file_path} 失败: {str(e)}")
        
        # 过滤空结果（没有提取到数值的条件）
        self.results = {k: v for k, v in self.results.items() if v}
        
        if not self.results:
            raise RuntimeError("没有从日志中提取到符合条件的数值数据！")
        
        return self.results