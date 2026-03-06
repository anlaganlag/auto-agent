"""测试工具注入"""

import sys
from pathlib import Path
import tempfile
import shutil

sys.path.insert(0, str(Path(__file__).parent))

from auto_agent.sandbox.executor import CodeExecutor, TOOLS_CODE


def test_tools_injection():
    """测试工具注入是否正确"""

    work_dir = Path(tempfile.mkdtemp(prefix="tools_test_"))
    print(f"工作目录: {work_dir}")

    try:
        executor = CodeExecutor(work_dir=str(work_dir), timeout=30)

        # 测试使用工具函数的代码
        code = '''
# 使用内置工具函数
file_write("test.txt", "Hello from tool!")
print(file_read("test.txt"))
print(file_list("."))
'''

        result = executor.execute(code, inject_globals={"tools": True})

        print(f"\n成功: {result.success}")
        print(f"STDOUT: {result.stdout}")
        print(f"STDERR: {result.stderr}")

        if result.success:
            print("\n✅ 工具注入成功！")
        else:
            print("\n❌ 工具注入失败")

    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


if __name__ == "__main__":
    test_tools_injection()
