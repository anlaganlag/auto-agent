"""
Agent 执行结果
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Result:
    """执行结果"""

    success: bool
    output: str = ""
    error: str = ""
    history: list[dict[str, Any]] = field(default_factory=list)
    attempts: int = 1
