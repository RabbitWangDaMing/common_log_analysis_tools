import re

def extract_value_between_chars(line: str, contain_char: str, start_char: str, end_char: str) -> float | None:
    """
    从日志行中提取数值（新增包含字符筛选）
    :param line: 待匹配的日志行
    :param contain_char: 包含字符（为空则不过滤）
    :param start_char: 起始字符（前边界）
    :param end_char: 结束字符（后边界）
    :return: 提取的数值（失败返回None）
    """
    # 第一步：过滤包含指定字符的行（为空则跳过过滤）
    if contain_char.strip():
        # 不区分大小写，支持多个包含字符（用逗号分隔）
        contain_chars = [c.strip() for c in contain_char.split(',') if c.strip()]
        if not any(char.lower() in line.lower() for char in contain_chars):
            return None
    
    # 第二步：提取起始字符和结束字符之间的数值（自动忽略空格）
    if not start_char or not end_char:
        return None
    
    pattern = (
        re.escape(start_char) + r'\s*'  # 起始字符 + 任意空格
        r'([+-]?\d+\.?\d*|\.?\d+)'       # 数值（整数/小数/正负号）
        r'\s*' + re.escape(end_char)    # 任意空格 + 结束字符
    )
    
    # 搜索匹配（不区分大小写）
    match = re.search(pattern, line, re.IGNORECASE)
    
    if match:
        try:
            return float(match.group(1))
        except (ValueError, TypeError):
            return None
    return None