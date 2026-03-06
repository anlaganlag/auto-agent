"""
Agent 核心逻辑
"""

import re
from pathlib import Path
from typing import Any

from ..config import Config
from ..llm.baidu_client import BaiduLLMClient
from ..llm.prompts import SYSTEM_PROMPT, build_initial_prompt, build_error_fix_prompt
from ..llm.code_extractor import extract_code
from ..sandbox.executor import CodeExecutor, ExecutionResult
from ..sandbox.safety import SafetyChecker
from ..tools.files import get_tools as get_file_tools
from ..tools.shell import get_tools as get_shell_tools
from ..tools.http import get_tools as get_http_tools
from .context import AgentContext, ErrorRecord
from .result import Result


class Agent:
    """自主执行 Agent"""

    def __init__(self, config: Config | None = None, work_dir: str | None = None):
        self.config = config or Config.from_env()

        # 工作目录
        self.work_dir = Path(work_dir or self.config.work_dir)
        self.work_dir.mkdir(parents=True, exist_ok=True)

        # 初始化组件
        self.llm = BaiduLLMClient(
            api_key=self.config.llm_api_key,
            base_url=self.config.llm_base_url,
            model=self.config.llm_model,
        )
        self.safety_checker = SafetyChecker()
        self.executor = CodeExecutor(
            work_dir=str(self.work_dir),
            timeout=self.config.execution_timeout,
            safety_checker=self.safety_checker,
        )

        # 工具函数
        self.tools = self._build_tools()

    def _build_tools(self) -> dict[str, Any]:
        """构建工具函数字典"""
        tools = {}

        # 文件工具
        tools.update(get_file_tools(str(self.work_dir)))

        # Shell 工具
        if self.config.allow_shell:
            tools.update(get_shell_tools(str(self.work_dir), self.config.execution_timeout))

        # HTTP 工具
        if self.config.allow_network:
            tools.update(get_http_tools(self.config.execution_timeout))

        return tools

    def run(self, request: str) -> Result:
        """
        执行任务

        Args:
            request: 用户请求

        Returns:
            Result
        """
        if not request or not request.strip():
            return Result(
                success=False,
                error="请求不能为空",
                attempts=0,
            )

        context = AgentContext(
            request=request,
            working_dir=str(self.work_dir),
        )

        last_code = None
        last_error = None

        for attempt in range(1, self.config.max_retries + 1):
            # 构建提示词
            if attempt == 1:
                prompt = build_initial_prompt(request)
            else:
                prompt = build_error_fix_prompt(
                    original_request=request,
                    last_code=last_code or "",
                    error_message=last_error or "",
                    attempt=attempt,
                    max_attempts=self.config.max_retries,
                )

            # LLM 生成代码
            try:
                response = self.llm.generate(
                    prompt=prompt,
                    system_prompt=SYSTEM_PROMPT,
                )
            except Exception as e:
                return Result(
                    success=False,
                    error=f"LLM 调用失败: {e}",
                    attempts=attempt,
                    history=[{"attempt": attempt, "error": str(e)}],
                )

            # 提取代码
            code = extract_code(response)
            if not code:
                context.add_error("", "未能从响应中提取代码", 1)
                last_error = "未能从响应中提取代码"
                continue

            last_code = code

            # 安全检查
            is_safe, safety_error = self.safety_checker.check(code)
            if not is_safe:
                context.add_error(code, safety_error or "安全检查失败", 1)
                last_error = safety_error
                continue

            # 执行代码
            exec_result = self.executor.execute(code, self.tools)

            if exec_result.success:
                return Result(
                    success=True,
                    output=exec_result.stdout,
                    attempts=attempt,
                    history=[{"attempt": attempt, "code": code, "success": True}],
                )

            # 记录错误
            last_error = exec_result.stderr
            context.add_error(code, exec_result.stderr, exec_result.exit_code)

        # 达到最大重试次数
        return Result(
            success=False,
            error="达到最大重试次数",
            attempts=self.config.max_retries,
            history=[{"attempt": i + 1, "error": str(e)} for i, e in enumerate(context.errors)],
        )

    def test_llm(self) -> tuple[bool, str]:
        """测试 LLM 连接"""
        return self.llm.test_connection()
