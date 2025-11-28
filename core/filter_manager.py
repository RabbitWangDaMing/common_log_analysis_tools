from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class FilterCondition:
    """筛选条件数据类（新增包含字符筛选）"""
    id: int
    name: str  # 条件名称（如"条件1"）
    contain_char: str = ""  # 包含字符（可选，为空则不过滤）
    start_char: str = ""    # 起始字符（必填）
    end_char: str = ""      # 结束字符（必填）

class FilterManager:
    """筛选条件管理器"""
    def __init__(self):
        self.conditions: List[FilterCondition] = []
        self.next_id = 0
    
    def add_condition(self, name: str = "") -> FilterCondition:
        """添加新的筛选条件"""
        if not name:
            name = f"条件{len(self.conditions) + 1}"
        condition = FilterCondition(
            id=self.next_id,
            name=name
        )
        self.conditions.append(condition)
        self.next_id += 1
        return condition
    
    def remove_condition(self, condition_id: int) -> None:
        """移除指定ID的筛选条件"""
        self.conditions = [cond for cond in self.conditions if cond.id != condition_id]
        # 更新条件名称（重新编号）
        for idx, cond in enumerate(self.conditions):
            cond.name = f"条件{idx + 1}"
    
    def get_valid_conditions(self) -> List[FilterCondition]:
        """获取有效的筛选条件（起始字符和结束字符都非空）"""
        valid = []
        for cond in self.conditions:
            if cond.start_char.strip() and cond.end_char.strip():
                valid.append(cond)
        return valid
    
    def clear_all(self) -> None:
        """清空所有筛选条件"""
        self.conditions.clear()
        self.next_id = 0