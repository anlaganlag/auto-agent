"""
提示词模板
"""


SYSTEM_PROMPT = """你是一个自主执行 Agent，能够生成并执行 Python 代码来完成任务。

【能力】
- 文件读写操作
- 执行 Shell 命令
- HTTP 请求

【规则】
1. 只生成 Python 代码，用 ```python ``` 包裹
2. 代码必须完整、可独立执行
3. 不使用交互式输入(input)
4. 文件路径使用相对路径
5. 优先考虑安全性，避免危险操作

【输出格式】
先简要说明思路，然后给出代码：
```python
# 你的代码
```
"""

ERROR_FIX_PROMPT = """
上次执行的代码失败了，请分析错误并修复。

<task>
{original_request}
</task>

<previous_code>
```python
{last_code}
```
</previous_code>

<error>
{error_message}
</error>

<instruction>
分析错误原因并提供修复后的完整代码。不要重复相同的错误。
</instruction>
"""


def build_initial_prompt(request: str) -> str:
    """构建初始提示词"""
    return f"请完成以下任务：\n\n{request}"


def build_error_fix_prompt(
    original_request: str,
    last_code: str,
    error_message: str,
    attempt: int,
    max_attempts: int,
) -> str:
    """构建错误修复提示词"""
    return ERROR_FIX_PROMPT.format(
        original_request=original_request,
        last_code=last_code,
        error_message=error_message,
    )
