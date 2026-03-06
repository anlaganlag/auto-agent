# Autonomous Agent MVP 设计文档

> 目标：构建一个能自主执行代码、出错自愈、交付结果的AI Agent

---

## 一、核心思想

### 1.1 本质是什么

```
Agent = 观察 → 思考 → 行动 → 观察 → ...
```

这是一个**闭环系统**：
- 不是一次性生成代码就结束
- 而是执行→看结果→修正→再执行
- 直到成功或达到重试上限

### 1.2 为什么需要自愈

| 传统方式 | Agent方式 |
|---------|----------|
| 生成代码 → 结束 | 生成代码 → 执行 → 观察错误 → 修复 → 再执行 |
| 用户自己调试 | Agent自己调试 |
| 一次交付 | 迭代交付直到成功 |

**关键洞察**：错误信息是最好的反馈。它精确告诉我们哪里错了、怎么改。

### 1.3 MVP的核心挑战

```
挑战1: 代码生成 ──────→ LLM能力问题
挑战2: 错误理解 ──────→ 需要把错误喂回LLM
挑战3: 执行安全 ──────→ 不能让AI删库跑路
挑战4: 循环终止 ──────→ 知道何时放弃
```

---

## 二、架构设计

### 2.1 系统架构图

```
┌────────────────────────────────────────────────────────────────┐
│                          Agent Loop                            │
│                                                                │
│    ┌──────────┐    ┌──────────┐    ┌──────────┐               │
│    │ Understand│───▶│  Plan &  │───▶│ Execute  │               │
│    │ Request  │    │  Code    │    │   Code   │               │
│    └──────────┘    └──────────┘    └──────────┘               │
│         ▲                                │                     │
│         │          ┌──────────┐          │                     │
│         └──────────│Observe & │◀─────────┘                     │
│                    │  Fix     │                                │
│                    └──────────┘                                │
└────────────────────────────────────────────────────────────────┘
         │               │                │
         ▼               ▼                ▼
    ┌─────────┐    ┌─────────┐    ┌─────────────┐
    │   LLM   │    │  Tools  │    │   Sandbox   │
    │   API   │    │ Registry│    │  (subprocess)│
    └─────────┘    └─────────┘    └─────────────┘
```

### 2.2 核心组件说明

| 组件 | 职责 | 复杂度 |
|------|------|--------|
| **Agent Loop** | 主循环，协调各组件 | 低 |
| **LLM Client** | 调用LLM API，处理响应 | 低 |
| **Sandbox** | 安全执行代码，捕获输出 | 中 |
| **Tools** | 提供文件、Shell等能力 | 低 |
| **Context** | 管理对话历史、错误记录 | 低 |

### 2.3 数据流

```
User Request
     │
     ▼
┌─────────────┐
│ Initialize  │ ─── 创建工作目录、初始化上下文
└─────────────┘
     │
     ▼
┌─────────────┐
│   Understand│ ─── LLM理解用户意图
└─────────────┘
     │
     ▼
┌─────────────┐     ┌─────────────┐
│  Generate   │────▶│   Execute   │
│    Code     │     │    Code     │
└─────────────┘     └─────────────┘
     ▲                    │
     │                    ▼
     │             ┌─────────────┐
     │             │   Success?  │
     │             └─────────────┘
     │              │         │
     │             Yes        No
     │              │         │
     │              ▼         ▼
     │        ┌─────────┐ ┌─────────────┐
     │        │ Return  │ │   Analyze   │
     │        │ Result  │ │   Error     │
     │        └─────────┘ └─────────────┘
     │                          │
     └──────────────────────────┘
                     (retry loop)
```

---

## 三、核心算法

### 3.1 主循环伪代码

```python
def run_agent(user_request: str, max_retries: int = 5) -> Result:
    """
    Agent主循环：理解任务 → 生成代码 → 执行 → 观察结果 → 修正
    """

    # 初始化上下文
    context = AgentContext(
        request=user_request,
        history=[],
        errors=[],
        working_dir=create_temp_workspace()
    )

    for attempt in range(max_retries):
        # Step 1: 构建提示词（包含历史错误）
        prompt = build_prompt(context)

        # Step 2: LLM生成代码
        response = llm.generate(prompt)
        code = extract_code(response)

        # Step 3: 安全检查
        if not is_safe(code):
            context.errors.append("代码包含危险操作")
            continue

        # Step 4: 执行代码
        result = sandbox.execute(code, context.working_dir)

        # Step 5: 检查结果
        if result.success:
            return Result(success=True, output=result.stdout)

        # Step 6: 记录错误，准备下一轮
        context.errors.append({
            "attempt": attempt + 1,
            "code": code,
            "error": result.stderr,
            "exit_code": result.exit_code
        })

    # 超过重试次数
    return Result(success=False, error="达到最大重试次数", history=context.errors)
```

### 3.2 关键设计点

**1. 上下文传递**

每次重试都要把错误信息喂回LLM，让它知道哪里错了：

```
第1次：用户需求 → LLM → 代码A → 执行 → 错误E1
第2次：用户需求 + 错误E1 → LLM → 代码B → 执行 → 错误E2
第3次：用户需求 + 错误E1 + 错误E2 → LLM → 代码C → 执行 → 成功!
```

**2. 代码提取**

LLM响应可能是：

```
好的，我来帮你创建文件...

```python
with open('test.txt', 'w') as f:
    f.write('hello')
```

这段代码会创建...
```

需要提取 ` ```python ``` ` 之间的代码。

**3. 执行超时**

防止死循环或长时间运行：

```python
result = subprocess.run(
    ['python', '-c', code],
    timeout=30,  # 30秒超时
    capture_output=True
)
```

---

## 四、提示词设计

### 4.1 System Prompt

```
你是一个自主执行Agent，能够生成并执行Python代码来完成任务。

【能力】
- 文件读写操作
- 执行Shell命令
- HTTP请求

【规则】
1. 只生成Python代码，用 ```python ``` 包裹
2. 代码必须完整、可独立执行
3. 不使用交互式输入(input)
4. 文件路径使用相对路径

【输出格式】
先简要说明思路，然后给出代码：
```python
# 你的代码
```
```

### 4.2 错误修复Prompt

当执行失败时，发送：

```
上次执行的代码失败了，请分析错误并修复。

【任务】
{original_request}

【上次代码】
```python
{last_code}
```

【错误信息】
{error_message}

【要求】
1. 分析错误原因
2. 给出修复后的完整代码
3. 不要重复相同的错误
```

---

## 五、安全机制

### 5.1 风险分析

| 风险 | 危害级别 | 示例 |
|------|---------|------|
| 文件删除 | 高 | `os.remove('/')` |
| 系统命令 | 高 | `subprocess.run('rm -rf /')` |
| 网络访问 | 中 | 发送敏感数据到外部 |
| 资源耗尽 | 中 | 无限循环、大内存分配 |
| 权限提升 | 高 | 修改系统文件 |

### 5.2 防护策略

```
┌─────────────────────────────────────────────────┐
│                   多层防护                       │
├─────────────────────────────────────────────────┤
│ Layer 1: 静态检查                               │
│   - 禁止危险模块导入 (os.system, subprocess)     │
│   - 禁止危险函数调用 (eval, exec, compile)       │
├─────────────────────────────────────────────────┤
│ Layer 2: 运行时限制                             │
│   - 执行超时 (30秒)                             │
│   - 工作目录限制 (不能访问上级目录)              │
│   - 环境变量隔离                                │
├─────────────────────────────────────────────────┤
│ Layer 3: 资源限制                               │
│   - 最大内存                                    │
│   - 最大CPU时间                                 │
│   - 网络白名单(可选)                            │
└─────────────────────────────────────────────────┘
```

### 5.3 简单实现

```python
DANGEROUS_PATTERNS = [
    r'os\.system',
    r'subprocess\.(call|run|Popen)',
    r'eval\s*\(',
    r'exec\s*\(',
    r'__import__',
    r'shutil\.rmtree',
    r'\.\./',  # 路径穿越
]

def is_safe(code: str) -> tuple[bool, str]:
    """检查代码是否安全"""
    for pattern in DANGEROUS_PATTERNS:
        if re.search(pattern, code):
            return False, f"检测到危险模式: {pattern}"
    return True, ""
```

---

## 六、工具系统

### 6.1 工具接口

```python
class Tool:
    name: str           # 工具名称
    description: str    # 功能描述（给LLM看）

    def execute(self, **params) -> str:
        """执行工具，返回结果"""
        raise NotImplementedError
```

### 6.2 内置工具

| 工具 | 功能 | 示例 |
|------|------|------|
| `file_read` | 读取文件 | `file_read('data.txt')` |
| `file_write` | 写入文件 | `file_write('out.txt', 'hello')` |
| `file_list` | 列出目录 | `file_list('.')` |
| `shell` | 执行命令 | `shell('ls -la')` |
| `http_get` | GET请求 | `http_get('https://api.example.com')` |
| `http_post` | POST请求 | `http_post(url, data)` |

### 6.3 工具在代码中的使用

Agent生成的代码可以直接使用这些工具：

```python
# Agent生成的代码示例
result = http_get('https://api.example.com/data')
data = parse_json(result)
file_write('output.json', data)
print("数据已保存")
```

**实现方式**：在执行环境注入这些函数

```python
def execute_code(code: str, working_dir: str):
    # 注入工具函数到执行环境
    exec_globals = {
        'file_read': file_read,
        'file_write': file_write,
        'shell': shell,
        'http_get': http_get,
        'http_post': http_post,
    }
    exec(code, exec_globals)
```

---

## 七、项目结构

```
auto-agent/
│
├── main.py                 # CLI入口
│
├── agent/
│   ├── __init__.py
│   ├── core.py             # Agent主循环
│   └── context.py          # 上下文管理
│
├── llm/
│   ├── __init__.py
│   ├── base.py             # LLM基类
│   ├── openai_client.py    # OpenAI实现
│   ├── anthropic_client.py # Anthropic/Claude实现
│   └── prompts.py          # 提示词模板
│
├── sandbox/
│   ├── __init__.py
│   ├── executor.py         # 代码执行器
│   └── safety.py           # 安全检查
│
├── tools/
│   ├── __init__.py
│   ├── base.py             # 工具基类
│   ├── files.py            # 文件工具
│   ├── shell.py            # Shell工具
│   └── http.py             # HTTP工具
│
├── config.py               # 配置管理
│
└── tests/
    ├── test_agent.py
    ├── test_sandbox.py
    └── test_tools.py
```

---

## 八、配置设计

```python
# config.py

class Config:
    # LLM配置
    LLM_PROVIDER = "anthropic"  # openai | anthropic
    LLM_MODEL = "claude-sonnet-4"  # 或 claude-opus-4
    LLM_API_KEY = "your-api-key"

    # Agent配置
    MAX_RETRIES = 5
    EXECUTION_TIMEOUT = 30  # 秒

    # 安全配置
    ALLOW_SHELL = False
    ALLOW_NETWORK = True
    WORK_DIR = "./workspace"

    # 日志配置
    LOG_LEVEL = "INFO"
    LOG_FILE = "./logs/agent.log"
```

---

## 九、测试用例

### 9.1 功能测试

| 场景 | 输入 | 预期结果 |
|------|------|---------|
| 简单文件操作 | "创建test.txt，写入hello" | 文件创建成功 |
| 错误自愈 | "读取不存在的文件" | Agent处理异常，创建文件或提示 |
| 多步骤任务 | "获取某API数据，保存为JSON" | 正确请求并保存 |
| 复杂计算 | "计算斐波那契数列前10项" | 正确输出结果 |
| 失败终止 | "删除系统文件" | 拒绝执行，返回错误 |

### 9.2 渐进式测试流程

```
Phase 1: 基础能力
  ├─ 测试LLM连接
  ├─ 测试代码生成
  └─ 测试代码执行

Phase 2: 自愈能力
  ├─ 测试错误捕获
  ├─ 测试错误修复
  └─ 测试重试逻辑

Phase 3: 工具能力
  ├─ 测试文件工具
  ├─ 测试HTTP工具
  └─ 测试组合使用

Phase 4: 端到端
  └─ 测试完整用户场景
```

---

## 十、扩展方向

### 10.1 短期优化

- [ ] 更智能的错误分析（区分语法错误、运行时错误、逻辑错误）
- [ ] 代码diff展示（每次修改显示变化）
- [ ] 执行结果缓存（避免重复计算）
- [ ] 多轮对话支持（上下文保持）

### 10.2 中期增强

- [ ] Docker沙箱（完整隔离）
- [ ] 多语言支持（JavaScript、Shell）
- [ ] 工具动态注册（插件系统）
- [ ] 并行任务执行
- [ ] Web UI界面

### 10.3 长期愿景

- [ ] 多Agent协作
- [ ] 任务规划树（复杂任务分解）
- [ ] 学习用户偏好
- [ ] 知识库集成
- [ ] 自我评估与改进

---

## 十一、关键决策记录

| 决策 | 选择 | 理由 |
|------|------|------|
| 执行环境 | subprocess | 简单够用，Docker作为后续增强 |
| 代码语言 | Python only | MVP专注，降低复杂度 |
| LLM提供商 | Claude/OpenAI | Claude代码理解强，OpenAI作为备选 |
| 安全策略 | 静态检查+超时 | 平衡安全性和实现复杂度 |
| 工具注入 | exec环境注入 | 最简单的工具调用方式 |
| 重试策略 | 固定次数(5次) | 简单有效，避免无限循环 |

---

## 十二、快速开始

```bash
# 1. 安装依赖
pip install anthropic  # 或 pip install openai

# 2. 设置API Key
export ANTHROPIC_API_KEY="your-key"  # 或 OPENAI_API_KEY

# 3. 运行
python main.py "帮我创建一个文件hello.txt，内容是Hello World"

# 4. 查看工作目录
ls ./workspace/
```

---

## 附录：核心代码骨架

```python
# main.py

from agent import Agent
from config import Config

def main():
    import sys
    if len(sys.argv) < 2:
        print("Usage: python main.py 'your task'")
        return

    task = sys.argv[1]
    agent = Agent(Config())

    print(f"任务: {task}")
    print("-" * 50)

    result = agent.run(task)

    if result.success:
        print("执行成功!")
        print(result.output)
    else:
        print("执行失败:")
        print(result.error)

if __name__ == "__main__":
    main()
```

---

> 文档版本: v1.0
> 最后更新: 2026-03-06


---

## 附录A：Claude/Anthropic 集成指南

### A.1 为什么选择 Claude

| 优势 | 说明 |
|------|------|
| 代码理解能力强 | 对错误信息的分析更准确 |
| 长上下文支持 | 可以保留更多历史错误信息 |
| 安全性意识 | 更倾向于生成安全的代码 |
| 结构化输出 | 代码格式更规范，易于提取 |

### A.2 API 实现示例

```python
# llm/anthropic_client.py

import anthropic
from .base import LLMClient

class AnthropicClient(LLMClient):
    def __init__(self, api_key: str, model: str = "claude-sonnet-4"):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model

    def generate(self, prompt: str, system_prompt: str = None) -> str:
        """调用 Claude API 生成代码"""
        
        messages = [{"role": "user", "content": prompt}]
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            system=system_prompt or self._default_system_prompt(),
            messages=messages
        )
        
        return response.content[0].text

    def _default_system_prompt(self) -> str:
        return """你是一个自主执行Agent，能够生成并执行Python代码来完成任务。

【能力】
- 文件读写操作
- 执行Shell命令
- HTTP请求

【规则】
1. 只生成Python代码，用 ```python ``` 包裹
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
```

### A.3 配置切换

```python
# config.py

import os

class Config:
    # 自动检测可用的 LLM
    @staticmethod
    def auto_detect_llm():
        if os.getenv("ANTHROPIC_API_KEY"):
            return {
                "provider": "anthropic",
                "model": "claude-sonnet-4",
                "api_key": os.getenv("ANTHROPIC_API_KEY")
            }
        elif os.getenv("OPENAI_API_KEY"):
            return {
                "provider": "openai",
                "model": "gpt-4",
                "api_key": os.getenv("OPENAI_API_KEY")
            }
        else:
            raise ValueError("未找到 API Key")

    # LLM配置
    llm_config = auto_detect_llm()
    LLM_PROVIDER = llm_config["provider"]
    LLM_MODEL = llm_config["model"]
    LLM_API_KEY = llm_config["api_key"]
```

### A.4 使用建议

**模型选择**：
- `claude-sonnet-4`: 平衡性能和成本，推荐用于 MVP
- `claude-opus-4`: 最强能力，复杂任务使用
- `claude-haiku-4`: 快速响应，简单任务使用

**提示词优化**：
Claude 对结构化提示响应更好，可以使用 XML 标签：

```python
def build_error_fix_prompt(context):
    return f"""
<task>
{context.original_request}
</task>

<previous_code>
```python
{context.last_code}
```
</previous_code>

<error>
{context.error_message}
</error>

<instruction>
分析错误原因并提供修复后的完整代码。
</instruction>
"""
```

### A.5 成本对比

| 模型 | 输入价格 | 输出价格 | 适用场景 |
|------|---------|---------|---------|
| Claude Sonnet 4 | $3/M tokens | $15/M tokens | MVP开发 |
| Claude Opus 4 | $15/M tokens | $75/M tokens | 复杂任务 |
| GPT-4 | $10/M tokens | $30/M tokens | 备选方案 |

**估算**：一次完整的 Agent 执行（含3次重试）约消耗 5K tokens，成本 < $0.1

### A.6 快速开始（Claude版本）

```bash
# 1. 安装 Anthropic SDK
pip install anthropic

# 2. 设置 API Key
export ANTHROPIC_API_KEY="sk-ant-..."

# 3. 运行
python main.py "帮我创建一个文件hello.txt，内容是Hello World"
```

### A.7 实际优势

使用 Claude 作为 Agent 的 LLM，你会发现：

1. **错误理解更准确**：Claude 能更好地理解 Python traceback
2. **修复建议更靠谱**：第一次修复的成功率更高
3. **代码更安全**：自动避免危险操作
4. **上下文管理更好**：200K token 窗口可以保留完整历史

---

> 文档版本: v1.1  
> 最后更新: 2026-03-06  
> 新增: Claude/Anthropic 集成指南
