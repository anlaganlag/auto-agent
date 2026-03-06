"""调试执行器"""

import sys
from pathlib import Path
import tempfile
import shutil

sys.path.insert(0, str(Path(__file__).parent))

from auto_agent.sandbox.executor import CodeExecutor
from auto_agent.sandbox.safety import SafetyChecker


def test_executor():
    """测试执行器"""

    work_dir = Path(tempfile.mkdtemp(prefix="executor_test_"))
    print(f"工作目录: {work_dir}")

    try:
        checker = SafetyChecker()
        executor = CodeExecutor(
            work_dir=str(work_dir),
            timeout=30,
            safety_checker=checker,
        )

        code = '''# 创建文件并写入内容
with open('hello.txt', 'w', encoding='utf-8') as f:
    f.write('Hello World')

print("文件 hello.txt 创建成功，内容已写入。")
'''

        print("\n" + "=" * 60)
        print("安全检查...")
        is_safe, error = checker.check(code)
        print(f"安全: {is_safe}, 错误: {error}")

        print("\n" + "=" * 60)
        print("执行代码...")
        result = executor.execute(code)

        print(f"\n成功: {result.success}")
        print(f"退出码: {result.exit_code}")
        print(f"STDOUT: {result.stdout}")
        print(f"STDERR: {result.stderr}")

        # 检查文件
        hello_file = work_dir / "hello.txt"
        if hello_file.exists():
            print(f"\n✅ 文件已创建: {hello_file.read_text()}")
        else:
            print(f"\n❌ 文件未创建")

    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


if __name__ == "__main__":
    test_executor()
