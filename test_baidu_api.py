"""测试百度千帆 Claude API 连通性"""

import os
from pathlib import Path

# 加载 .env
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    with open(env_path) as f:
        for line in f:
            if "=" in line:
                key, val = line.strip().split("=", 1)
                val = val.strip('"')
                os.environ[key] = val

import anthropic


def test_api():
    """测试 API 调用"""

    client = anthropic.Anthropic(
        api_key=os.getenv("ANTHROPIC_AUTH_TOKEN"),
        base_url=os.getenv("ANTHROPIC_BASE_URL"),
    )

    print("=" * 50)
    print("Testing Baidu Qianfan Claude API...")
    print(f"Base URL: {os.getenv('ANTHROPIC_BASE_URL')}")
    print(f"Model: {os.getenv('ANTHROPIC_MODEL')}")
    print("=" * 50)

    try:
        response = client.messages.create(
            model=os.getenv("ANTHROPIC_MODEL"),
            max_tokens=100,
            messages=[{
                "role": "user",
                "content": "请用一句话回答：1+1等于几？"
            }]
        )

        print("\n✅ API 连接成功!")

        # 百度千帆可能返回 ThinkingBlock，需要遍历找到 TextBlock
        text_content = None
        for block in response.content:
            if hasattr(block, 'text'):
                text_content = block.text
                break
            elif hasattr(block, 'thinking'):
                print(f"\n[思维链] {block.thinking[:100]}...")

        if text_content:
            print(f"\n模型回复: {text_content}")
        else:
            print(f"\n[原始响应] {response.content}")

        print(f"\nToken 使用: input={response.usage.input_tokens}, output={response.usage.output_tokens}")
        return True

    except Exception as e:
        print(f"\n❌ API 调用失败: {e}")
        return False


if __name__ == "__main__":
    test_api()
