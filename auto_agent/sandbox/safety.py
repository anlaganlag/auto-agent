"""
代码安全检查
"""

import re
from typing import Optional


# 危险模式黑名单
DANGEROUS_PATTERNS = [
    # 系统命令
    r"os\.system\s*\(",
    r"subprocess\.(call|run|Popen)\s*\(",
    r"commands\.",
    # 代码执行
    r"\beval\s*\(",
    r"\bexec\s*\(",
    r"__import__\s*\(",
    r"compile\s*\(",
    # 文件系统破坏
    r"shutil\.rmtree",
    r"os\.remove\s*\(\s*['\"]/",  # 删除根目录
    r"os\.unlink",
    # 路径穿越
    r"\.\./",
    r"\.\.\\",
    # 危险模块
    r"import\s+pickle",
    r"from\s+pickle",
    r"import\s+marshal",
]

# 编译正则
COMPILED_PATTERNS = [re.compile(p) for p in DANGEROUS_PATTERNS]


class SafetyChecker:
    """安全检查器"""

    def __init__(self, strict: bool = False):
        self.strict = strict

    def check(self, code: str) -> tuple[bool, Optional[str]]:
        """
        检查代码是否安全

        Returns:
            (is_safe, error_message)
        """
        for pattern in COMPILED_PATTERNS:
            match = pattern.search(code)
            if match:
                return False, f"检测到危险模式: {match.group()}"

        return True, None

    def check_path(self, path: str, work_dir: str) -> tuple[bool, Optional[str]]:
        """
        检查路径是否安全（不允许越界）
        """
        import os
        from pathlib import Path

        # 解析绝对路径
        full_path = Path(work_dir) / path
        resolved_path = full_path.resolve()
        work_path = Path(work_dir).resolve()

        # 检查是否在工作目录内
        try:
            resolved_path.relative_to(work_path)
        except ValueError:
            return False, f"路径越界: {path}"

        return True, None
