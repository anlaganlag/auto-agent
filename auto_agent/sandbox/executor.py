"""
代码执行器
"""

import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any
from dataclasses import dataclass

from .safety import SafetyChecker


def get_python_executable() -> str:
    """获取可用的 Python 解释器"""
    # 优先使用当前运行的 Python
    return sys.executable or "python3"


# 预定义工具函数代码模板
TOOLS_CODE = '''
# ========== 内置工具函数 ==========

def file_read(path):
    """读取文件内容"""
    full_path = Path(".") / path
    if not full_path.exists():
        raise FileNotFoundError(f"文件不存在: {path}")
    return full_path.read_text(encoding="utf-8")

def file_write(path, content):
    """写入文件"""
    full_path = Path(".") / path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(content, encoding="utf-8")
    return f"文件写入成功: {path}"

def file_append(path, content):
    """追加写入文件"""
    full_path = Path(".") / path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    with open(full_path, "a", encoding="utf-8") as f:
        f.write(content)
    return f"内容已追加到: {path}"

def file_list(path="."):
    """列出目录内容"""
    full_path = Path(".") / path
    if not full_path.exists():
        raise FileNotFoundError(f"目录不存在: {path}")
    if not full_path.is_dir():
        raise NotADirectoryError(f"不是目录: {path}")
    items = []
    for item in sorted(full_path.iterdir()):
        item_type = "DIR " if item.is_dir() else "FILE"
        size = item.stat().st_size if item.is_file() else "-"
        items.append(f"{item_type}  {size:>10}  {item.name}")
    return "\\n".join(items) if items else "(空目录)"

def file_exists(path):
    """检查文件是否存在"""
    return (Path(".") / path).exists()

def shell(command, timeout=30):
    """执行 Shell 命令"""
    import subprocess
    dangerous = ["rm -rf /", "mkfs", "dd if=", "> /dev/sda"]
    for d in dangerous:
        if d in command:
            raise PermissionError(f"禁止执行危险命令: {d}")
    result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=timeout)
    output = result.stdout
    if result.stderr:
        output += f"\\n[STDERR] {result.stderr}"
    return output or "(无输出)"

def http_get(url, headers=None, timeout=30):
    """发送 HTTP GET 请求"""
    from urllib.request import Request, urlopen
    from urllib.error import URLError, HTTPError
    req = Request(url, method="GET")
    if headers:
        for k, v in headers.items():
            req.add_header(k, v)
    try:
        with urlopen(req, timeout=timeout) as resp:
            return resp.read().decode("utf-8")
    except HTTPError as e:
        return f"HTTP Error {e.code}: {e.reason}"
    except URLError as e:
        return f"URL Error: {e.reason}"

def http_post(url, data=None, json_data=None, headers=None, timeout=30):
    """发送 HTTP POST 请求"""
    import json
    from urllib.request import Request, urlopen
    from urllib.error import URLError, HTTPError
    req = Request(url, method="POST")
    if headers:
        for k, v in headers.items():
            req.add_header(k, v)
    body = None
    if json_data:
        body = json.dumps(json_data).encode("utf-8")
        req.add_header("Content-Type", "application/json")
    elif data:
        body = str(data).encode("utf-8")
    try:
        with urlopen(req, data=body, timeout=timeout) as resp:
            return resp.read().decode("utf-8")
    except HTTPError as e:
        return f"HTTP Error {e.code}: {e.reason}"
    except URLError as e:
        return f"URL Error: {e.reason}"

# ========== 工具函数定义结束 ==========

'''


@dataclass
class ExecutionResult:
    """执行结果"""

    success: bool
    stdout: str
    stderr: str
    exit_code: int


class CodeExecutor:
    """代码执行器"""

    def __init__(
        self,
        work_dir: str,
        timeout: int = 30,
        safety_checker: SafetyChecker | None = None,
    ):
        self.work_dir = Path(work_dir)
        self.timeout = timeout
        self.safety_checker = safety_checker or SafetyChecker()

        # 确保工作目录存在
        self.work_dir.mkdir(parents=True, exist_ok=True)

    def execute(
        self,
        code: str,
        inject_globals: dict[str, Any] | None = None,
    ) -> ExecutionResult:
        """
        执行 Python 代码

        Args:
            code: Python 代码
            inject_globals: 要注入的全局变量/函数

        Returns:
            ExecutionResult
        """
        # 安全检查
        is_safe, error = self.safety_checker.check(code)
        if not is_safe:
            return ExecutionResult(
                success=False,
                stdout="",
                stderr=f"安全检查失败: {error}",
                exit_code=1,
            )

        # 创建临时脚本文件
        script_path = self.work_dir / "_agent_script.py"

        # 构建代码（注入工具函数）
        injected_code = self._build_injected_code(code, inject_globals)
        script_path.write_text(injected_code)

        try:
            result = subprocess.run(
                [get_python_executable(), str(script_path)],
                capture_output=True,
                text=True,
                timeout=self.timeout,
                cwd=str(self.work_dir),
                env={
                    "PYTHONPATH": str(self.work_dir),
                    "PYTHONIOENCODING": "utf-8",
                },
            )

            return ExecutionResult(
                success=result.returncode == 0,
                stdout=result.stdout,
                stderr=result.stderr,
                exit_code=result.returncode,
            )

        except subprocess.TimeoutExpired:
            return ExecutionResult(
                success=False,
                stdout="",
                stderr=f"执行超时（超过 {self.timeout} 秒）",
                exit_code=124,
            )

        except Exception as e:
            return ExecutionResult(
                success=False,
                stdout="",
                stderr=f"执行异常: {e}",
                exit_code=1,
            )

    def _build_injected_code(
        self,
        code: str,
        inject_globals: dict[str, Any] | None = None,
    ) -> str:
        """构建注入工具函数后的代码"""

        # 基础导入
        imports = [
            "import os",
            "import sys",
            "import json",
            "import subprocess",
            "from pathlib import Path",
            "from typing import Optional, Any",
            "from urllib.request import Request, urlopen",
            "from urllib.error import URLError, HTTPError",
        ]

        # 使用预定义的工具函数代码
        tools_code = TOOLS_CODE if inject_globals else ""

        return "\n".join(imports) + "\n\n" + tools_code + "\n" + code
