"""
Auto Agent 配置管理
"""

import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Config:
    """Agent 配置"""

    # LLM 配置
    llm_api_key: str = field(default_factory=lambda: os.getenv("ANTHROPIC_AUTH_TOKEN", ""))
    llm_base_url: str = field(default_factory=lambda: os.getenv("ANTHROPIC_BASE_URL", ""))
    llm_model: str = field(default_factory=lambda: os.getenv("ANTHROPIC_MODEL", "glm-5"))

    # Agent 配置
    max_retries: int = 5
    execution_timeout: int = 30  # 秒

    # 安全配置
    allow_shell: bool = True
    allow_network: bool = True
    allowed_domains: list[str] = field(default_factory=lambda: ["*"])

    # 工作目录
    work_dir: str = "./workspace"

    # 日志配置
    log_level: str = "INFO"
    log_file: str = "./logs/agent.log"

    @classmethod
    def from_env(cls) -> "Config":
        """从环境变量加载配置"""
        # 加载 .env 文件
        env_path = Path.cwd() / ".env"
        if env_path.exists():
            with open(env_path) as f:
                for line in f:
                    if "=" in line and not line.startswith("#"):
                        key, val = line.strip().split("=", 1)
                        val = val.strip('"').strip("'")
                        os.environ[key] = val

        return cls()
