"""
Agent 上下文管理
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ErrorRecord:
    """错误记录"""

    attempt: int
    code: str
    error: str
    exit_code: int = 1


@dataclass
class AgentContext:
    """Agent 执行上下文"""

    request: str
    history: list[dict[str, Any]] = field(default_factory=list)
    errors: list[ErrorRecord] = field(default_factory=list)
    working_dir: str = "./workspace"

    def add_error(self, code: str, error: str, exit_code: int = 1) -> None:
        """添加错误记录"""
        self.errors.append(
            ErrorRecord(
                attempt=len(self.errors) + 1,
                code=code,
                error=error,
                exit_code=exit_code,
            )
        )

    def get_last_error(self) -> ErrorRecord | None:
        """获取最后一个错误"""
        return self.errors[-1] if self.errors else None

    def get_error_summary(self) -> str:
        """获取错误摘要"""
        if not self.errors:
            return ""

        summary = []
        for err in self.errors:
            summary.append(f"尝试 {err.attempt}: {err.error[:200]}")

        return "\n".join(summary)
