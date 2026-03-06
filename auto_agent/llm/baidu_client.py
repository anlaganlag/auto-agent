"""
百度千帆 LLM 客户端
"""

import os
from pathlib import Path

# 加载环境变量
env_path = Path.cwd() / ".env"
if env_path.exists():
    with open(env_path) as f:
        for line in f:
            if "=" in line and not line.startswith("#"):
                key, val = line.strip().split("=", 1)
                val = val.strip('"').strip("'")
                os.environ[key] = val

import anthropic
from anthropic import Anthropic


class BaiduLLMClient:
    """百度千帆 Claude API 客户端"""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str | None = None,
    ):
        self.api_key = api_key or os.getenv("ANTHROPIC_AUTH_TOKEN", "")
        self.base_url = base_url or os.getenv("ANTHROPIC_BASE_URL", "")
        self.model = model or os.getenv("ANTHROPIC_MODEL", "glm-5")

        self.client = Anthropic(
            api_key=self.api_key,
            base_url=self.base_url,
        )

    def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        max_tokens: int = 4096,
    ) -> str:
        """调用 API 生成响应"""

        response = self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": prompt}],
        )

        # 处理百度千帆的 ThinkingBlock
        text_content = None
        for block in response.content:
            if hasattr(block, "text"):
                text_content = block.text
                break

        if text_content is None:
            # 如果没有找到 text，尝试获取任何可用内容
            if response.content:
                text_content = str(response.content[0])

        return text_content or ""

    def test_connection(self) -> tuple[bool, str]:
        """测试 API 连接"""
        try:
            response = self.generate("你好，请回复 'OK'")
            return True, response
        except Exception as e:
            return False, str(e)
