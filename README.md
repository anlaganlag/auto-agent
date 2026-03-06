# 🤖 Auto Agent

> A self-healing AI agent that generates, executes, and automatically fixes code until tasks are completed.

[![Tests](https://img.shields.io/badge/tests-18%2F18%20passing-brightgreen)](auto_agent/tests/test_acceptance.py)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

---

## ✨ Features

- 🔄 **Self-Healing**: Automatically retries and fixes errors (up to 5 attempts)
- 🛠️ **Tool System**: File operations, shell commands, HTTP requests
- 🔒 **Security**: Multi-layer protection against dangerous operations
- 🧪 **Well-Tested**: 18 acceptance tests covering all core functionality
- 🚀 **Production Ready**: 95/100 quality score

---

## 🎯 How It Works

```
User Request → LLM Generates Code → Execute → Success? 
                     ↑                           ↓
                     └─── Analyze Error ←── Failure
```

The agent observes errors, understands them, and automatically fixes the code until the task succeeds.

---

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/anlaganlag/auto-agent.git
cd auto-agent

# Install dependencies
pip install anthropic pytest

# Configure API key
cp .env.example .env
# Edit .env and add your API credentials
```

### Configuration

Create a `.env` file:

```bash
ANTHROPIC_AUTH_TOKEN=your-api-key-here
ANTHROPIC_BASE_URL=https://api.anthropic.com
ANTHROPIC_MODEL=claude-sonnet-4
```

### Usage

```python
from auto_agent import Agent, Config

# Create agent
agent = Agent(Config())

# Run a task
result = agent.run("Create a file hello.txt with content 'Hello World'")

if result.success:
    print(f"✅ Task completed: {result.output}")
else:
    print(f"❌ Task failed: {result.error}")
```

---

## 📚 Examples

### Example 1: File Operations

```python
agent.run("Create 3 files named data1.txt, data2.txt, data3.txt with timestamps")
```

**Output:**
```
✅ Task completed in 2 attempts
Files created: data1.txt, data2.txt, data3.txt
```

### Example 2: HTTP Request

```python
agent.run("Fetch data from https://api.github.com/users/github and save as JSON")
```

**Output:**
```
✅ HTTP request successful
✅ Data saved to github_user.json
```

### Example 3: Error Self-Healing

```python
agent.run("Read the content of data.txt")
```

**Process:**
```
❌ Attempt 1: FileNotFoundError: data.txt does not exist
🔄 Attempt 2: Creating empty file and reading...
✅ Task completed: (empty file)
```

---

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest auto_agent/tests/test_acceptance.py -v

# Run specific test category
pytest auto_agent/tests/test_acceptance.py -k "test_basic" -v

# Run with coverage
pytest auto_agent/tests/test_acceptance.py --cov=auto_agent
```

**Test Results:**
```
======================== 18 passed in 333.00s ========================

✅ Basic Capabilities (3/3)
✅ Error Self-Healing (3/3)
✅ Tool Capabilities (3/3)
✅ Security (3/3)
✅ End-to-End (3/3)
✅ Edge Cases (3/3)
```

---

## 🏗️ Architecture

```
auto_agent/
├── agent/          # Core agent loop
│   ├── core.py     # Main agent logic
│   ├── context.py  # Context management
│   └── result.py   # Result types
├── llm/            # LLM integration
│   ├── baidu_client.py    # Baidu Qianfan client
│   ├── prompts.py         # Prompt templates
│   └── code_extractor.py  # Code extraction
├── sandbox/        # Code execution
│   ├── executor.py # Subprocess executor
│   └── safety.py   # Security checks
└── tools/          # Tool system
    ├── files.py    # File operations
    ├── shell.py    # Shell commands
    └── http.py     # HTTP requests
```

---

## 🔒 Security

The agent implements multiple security layers:

1. **Static Analysis**: Regex-based blacklist for dangerous patterns
   - Blocks: `eval()`, `exec()`, `os.system()`, `rm -rf /`, etc.

2. **Runtime Protection**:
   - Execution timeout (30 seconds default)
   - Working directory isolation
   - Path traversal prevention

3. **Test Validation**: All security mechanisms are tested

---

## 📊 Performance

| Metric | Value |
|--------|-------|
| Test Pass Rate | 100% (18/18) |
| Average Task Time | ~18 seconds |
| Max Retries | 5 (configurable) |
| Execution Timeout | 30 seconds (configurable) |

---

## 🛠️ Configuration

```python
from auto_agent import Config

config = Config(
    max_retries=5,              # Maximum retry attempts
    execution_timeout=30,       # Code execution timeout (seconds)
    allow_shell=True,           # Enable shell commands
    allow_network=True,         # Enable HTTP requests
    work_dir="./workspace",     # Working directory
)
```

---

## 📖 Documentation

- [Design Document](auto-agent-design.md) - Detailed architecture and design decisions
- [Difficulty Assessment](project-difficulty-assessment.md) - Project complexity analysis
- [Validation Report](mvp-validation-success.md) - Test results and validation

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

### Development Setup

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
pytest auto_agent/tests/ -v

# Run linting
flake8 auto_agent/
black auto_agent/
```

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- Built with [Anthropic Claude API](https://www.anthropic.com/)
- Tested with [Baidu Qianfan GLM-5](https://cloud.baidu.com/product/wenxinworkshop)
- Inspired by autonomous agent research

---

## 📬 Contact

- GitHub: [@anlaganlag](https://github.com/anlaganlag)
- Issues: [GitHub Issues](https://github.com/anlaganlag/auto-agent/issues)

---

## 🗺️ Roadmap

### v1.0 (Current - MVP)
- ✅ Core agent loop
- ✅ File/Shell/HTTP tools
- ✅ Error self-healing
- ✅ Security mechanisms

### v1.1 (Next)
- [ ] Logging system
- [ ] Progress display
- [ ] Improved error messages
- [ ] Streaming output

### v2.0 (Future)
- [ ] Docker sandbox
- [ ] Multi-language support (JavaScript, Shell)
- [ ] Plugin system
- [ ] Web UI
- [ ] Multi-agent collaboration

---

**⭐ Star this repo if you find it useful!**
