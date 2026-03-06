"""
Shell 命令工具
"""

import subprocess
from typing import Optional


def shell_exec(
    command: str,
    work_dir: str = ".",
    timeout: int = 30,
) -> str:
    """
    执行 Shell 命令

    Args:
        command: Shell 命令
        work_dir: 工作目录
        timeout: 超时时间（秒）

    Returns:
        命令输出
    """
    # 危险命令检查
    dangerous_commands = [
        "rm -rf /",
        "rm -rf /*",
        "mkfs",
        "dd if=",
        ":(){ :|:& };:",  # fork bomb
        "chmod -R 777 /",
        "chown -R",
        "> /dev/sda",
    ]

    for dangerous in dangerous_commands:
        if dangerous in command:
            raise PermissionError(f"禁止执行危险命令: {dangerous}")

    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=work_dir,
        )

        output = result.stdout
        if result.stderr:
            output += f"\n[STDERR] {result.stderr}"

        if result.returncode != 0:
            output += f"\n[EXIT CODE] {result.returncode}"

        return output.strip() or "(无输出)"

    except subprocess.TimeoutExpired:
        raise TimeoutError(f"命令执行超时（超过 {timeout} 秒）")


def get_tools(work_dir: str, timeout: int = 30) -> dict:
    """获取 Shell 工具"""
    return {
        "shell": lambda cmd: shell_exec(cmd, work_dir, timeout),
        "shell_exec": lambda cmd: shell_exec(cmd, work_dir, timeout),
    }
