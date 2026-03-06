"""
文件操作工具
"""

import os
from pathlib import Path
from typing import Optional


def file_read(path: str, work_dir: str = ".") -> str:
    """
    读取文件内容

    Args:
        path: 文件路径（相对路径）
        work_dir: 工作目录

    Returns:
        文件内容
    """
    full_path = Path(work_dir) / path

    if not full_path.exists():
        raise FileNotFoundError(f"文件不存在: {path}")

    return full_path.read_text(encoding="utf-8")


def file_write(path: str, content: str, work_dir: str = ".") -> str:
    """
    写入文件

    Args:
        path: 文件路径（相对路径）
        content: 文件内容
        work_dir: 工作目录

    Returns:
        操作结果信息
    """
    full_path = Path(work_dir) / path

    # 确保父目录存在
    full_path.parent.mkdir(parents=True, exist_ok=True)

    full_path.write_text(content, encoding="utf-8")

    return f"文件写入成功: {path}"


def file_append(path: str, content: str, work_dir: str = ".") -> str:
    """
    追加写入文件

    Args:
        path: 文件路径
        content: 追加内容
        work_dir: 工作目录

    Returns:
        操作结果信息
    """
    full_path = Path(work_dir) / path
    full_path.parent.mkdir(parents=True, exist_ok=True)

    with open(full_path, "a", encoding="utf-8") as f:
        f.write(content)

    return f"内容已追加到: {path}"


def file_delete(path: str, work_dir: str = ".") -> str:
    """
    删除文件

    Args:
        path: 文件路径
        work_dir: 工作目录

    Returns:
        操作结果信息
    """
    full_path = Path(work_dir) / path

    if not full_path.exists():
        raise FileNotFoundError(f"文件不存在: {path}")

    full_path.unlink()
    return f"文件已删除: {path}"


def file_list(path: str = ".", work_dir: str = ".") -> str:
    """
    列出目录内容

    Args:
        path: 目录路径
        work_dir: 工作目录

    Returns:
        目录内容列表
    """
    full_path = Path(work_dir) / path

    if not full_path.exists():
        raise FileNotFoundError(f"目录不存在: {path}")

    if not full_path.is_dir():
        raise NotADirectoryError(f"不是目录: {path}")

    items = []
    for item in sorted(full_path.iterdir()):
        item_type = "DIR " if item.is_dir() else "FILE"
        size = item.stat().st_size if item.is_file() else "-"
        items.append(f"{item_type}  {size:>10}  {item.name}")

    return "\n".join(items) if items else "(空目录)"


def file_exists(path: str, work_dir: str = ".") -> bool:
    """
    检查文件是否存在

    Args:
        path: 文件路径
        work_dir: 工作目录

    Returns:
        是否存在
    """
    return (Path(work_dir) / path).exists()


def get_tools(work_dir: str) -> dict:
    """获取所有文件工具函数"""
    return {
        "file_read": lambda p: file_read(p, work_dir),
        "file_write": lambda p, c: file_write(p, c, work_dir),
        "file_append": lambda p, c: file_append(p, c, work_dir),
        "file_delete": lambda p: file_delete(p, work_dir),
        "file_list": lambda p=".": file_list(p, work_dir),
        "file_exists": lambda p: file_exists(p, work_dir),
    }
