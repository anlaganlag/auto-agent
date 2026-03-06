"""调试 Agent 执行过程"""

import sys
from pathlib import Path
import tempfile
import shutil

sys.path.insert(0, str(Path(__file__).parent))

from auto_agent import Agent, Config
from auto_agent.llm.baidu_client import BaiduLLMClient
from auto_agent.llm.prompts import SYSTEM_PROMPT, build_initial_prompt
from auto_agent.llm.code_extractor import extract_code


def debug_llm_response():
    """调试 LLM 响应"""

    config = Config()
    llm = BaiduLLMClient(
        api_key=config.llm_api_key,
        base_url=config.llm_base_url,
        model=config.llm_model,
    )

    prompt = build_initial_prompt("创建文件 hello.txt，内容是 Hello World")

    print("=" * 60)
    print("发送请求到 LLM...")
    print("=" * 60)

    response = llm.generate(prompt=prompt, system_prompt=SYSTEM_PROMPT)

    print("\n" + "=" * 60)
    print("LLM 完整响应:")
    print("=" * 60)
    print(response)
    print("\n" + "=" * 60)

    # 提取代码
    code = extract_code(response)

    print("提取的代码:")
    print("=" * 60)
    if code:
        print(code)
    else:
        print("❌ 未能提取代码")

    print("\n" + "=" * 60)
    print("所有代码块:")
    print("=" * 60)

    import re
    all_blocks = re.findall(r"```(\w*)\n(.*?)```", response, re.DOTALL)
    for i, (lang, block) in enumerate(all_blocks, 1):
        print(f"\n--- 代码块 {i} (语言: {lang or '未指定'}) ---")
        print(block[:500])


if __name__ == "__main__":
    debug_llm_response()
