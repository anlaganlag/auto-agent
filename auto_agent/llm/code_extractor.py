"""
代码提取工具
"""

import re
from typing import Optional


def extract_code(response: str) -> Optional[str]:
    """
    从 LLM 响应中提取 Python 代码块

    Args:
        response: LLM 响应文本

    Returns:
        提取的代码，如果没有则返回 None
    """
    # 匹配 ```python ... ``` 格式
    pattern = r"```python\s*\n(.*?)```"
    matches = re.findall(pattern, response, re.DOTALL | re.IGNORECASE)

    if matches:
        # 返回最长的代码块
        return max(matches, key=len).strip()

    # 尝试匹配 ``` ... ``` 格式
    pattern = r"```\s*\n(.*?)```"
    matches = re.findall(pattern, response, re.DOTALL)

    if matches:
        # 检查是否看起来像 Python 代码
        for code in matches:
            if _looks_like_python(code):
                return code.strip()

    return None


def _looks_like_python(code: str) -> bool:
    """检查代码是否看起来像 Python"""
    python_keywords = [
        "def ",
        "import ",
        "from ",
        "print(",
        "return ",
        "if ",
        "for ",
        "while ",
        "class ",
        "with ",
        "try:",
        "except:",
    ]

    for keyword in python_keywords:
        if keyword in code:
            return True

    return False


def extract_all_code_blocks(response: str) -> list[str]:
    """
    提取所有代码块

    Args:
        response: LLM 响应文本

    Returns:
        代码块列表
    """
    pattern = r"```(?:python)?\s*\n(.*?)```"
    matches = re.findall(pattern, response, re.DOTALL | re.IGNORECASE)

    return [m.strip() for m in matches]
