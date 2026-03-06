"""手动测试 Agent 基本功能"""

import sys
from pathlib import Path
import tempfile
import shutil

# 添加路径
sys.path.insert(0, str(Path(__file__).parent))

from auto_agent import Agent, Config


def test_basic():
    """测试基本功能"""

    # 创建临时工作目录
    work_dir = Path(tempfile.mkdtemp(prefix="agent_test_"))
    print(f"工作目录: {work_dir}")

    try:
        # 创建 Agent
        config = Config()
        agent = Agent(config=config, work_dir=str(work_dir))

        # 测试 LLM 连接
        print("\n1. 测试 LLM 连接...")
        success, msg = agent.test_llm()
        print(f"   LLM 连接: {'✅' if success else '❌'} {msg[:50] if msg else ''}")

        # 测试简单任务
        print("\n2. 测试文件创建...")
        result = agent.run("创建文件 hello.txt，内容是 Hello World")
        print(f"   成功: {result.success}")
        print(f"   输出: {result.output[:200] if result.output else ''}")
        print(f"   错误: {result.error[:200] if result.error else ''}")

        # 检查文件
        hello_file = work_dir / "hello.txt"
        if hello_file.exists():
            print(f"   ✅ 文件已创建: {hello_file.read_text()}")
        else:
            print("   ❌ 文件未创建")

    finally:
        # 清理
        shutil.rmtree(work_dir, ignore_errors=True)
        print(f"\n清理工作目录: {work_dir}")


if __name__ == "__main__":
    test_basic()
