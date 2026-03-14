# Base Agent Framework 🚀

**The Genesis of Next-Gen AI Agent Workflow Frameworks**

> Build powerful AI applications with less code

[English](README.md) | [简体中文](README.zh.md)

---

## 🌟 Introduction

**Base Agent Framework** is a groundbreaking AI agent workflow framework designed for developers who want to build production-ready AI applications effortlessly.

Powered by **CrewAI** and **LangChain** dual engines, Base Agent redefines the agent development experience—**zero boilerplate, maximum flexibility, production-grade**.

---

## ✨ Key Features

### 🎯 Minimalist Development
- **3-Minute Setup**: Build complete workflows with just a few lines of code
- **Declarative Configuration**: Define agents through configuration, focus on business logic
- **Intelligent Prompting**: Automatic JSON formatting and structured output handling

### 🔧 Dual-Mode Flexibility
| Mode | Best For |
|------|----------|
| **Text Mode** | Free-form dialogue, creative generation |
| **Structured JSON Mode** | Structured data, strict format requirements |

### 🎨 Omni-Modal Support
- ✅ Text LLM (OpenAI/Claude/Qwen/etc.)
- ✅ **Web Search** - Real-time information retrieval
- ✅ Image generation & understanding
- ✅ Video generation (Wanx, etc.)
- ✅ Multi-agent orchestration workflows

### 🚀 Production-Ready
- Comprehensive error handling & retry mechanisms
- Execution history tracking & debugging
- Conditional execution & branching logic
- Flexible input/output mapping

---

## 🚀 Quick Start

```bash
pip install -r requirements.txt
```

### Basic Agent

```python
from pydantic import BaseModel, Field
from agents.base import BaseAgent, AgentConfig

# 1. Define output schema
class AnalysisOutput(BaseModel):
    summary: str = Field(description="Analysis summary")
    score: int = Field(description="Confidence score")

# 2. Create agent
class AnalystAgent(BaseAgent[AnalysisOutput]):
    def __init__(self):
        super().__init__(AgentConfig(
            name="data_analyst",
            role="Professional Data Analyst",
            goal="Provide high-quality data analysis",
            use_json_mode=True,
            json_schema=AnalysisOutput,
        ))
    
    def run(self, input_text: str) -> AnalysisOutput:
        return self._call_llm_with_schema(
            schema=self.config.json_schema,
            system_prompt=self.get_system_prompt(),
            user_content=input_text,
        )

# 3. Execute
agent = AnalystAgent()
result = agent.run("Analyze this dataset: ...")
print(result.summary)
```

### Web Search Agent

#### Option 1: OpenAI Web Search (Global)

```python
from agents.web_search_agent import WebSearchAgent, web_search

# Method 1: Use WebSearchAgent class
agent = WebSearchAgent()
result = agent.run("What are the latest developments in AI?")
print(result.answer)

# Method 2: Use simple function
answer = web_search("Weather in Beijing today")
print(answer)
```

#### Option 2: DashScope Web Search (China-friendly)

```python
from agents.dashscope_search_agent import DashScopeSearchAgent, dashscope_search

# Method 1: Use DashScopeSearchAgent class (with structured output)
agent = DashScopeSearchAgent(api_key="your-dashscope-key")
result = agent.run("中国最新科技新闻")
print(result.answer)
for item in result.search_results:
    print(f"- {item.title}: {item.url}")

# Method 2: Use simple function
answer = dashscope_search("北京今天天气", api_key="your-dashscope-key")
print(answer)
```

### Workflow Orchestration

```python
from workflow import SimpleWorkflow
from agents.base import BaseAgent

# Create workflow
workflow = SimpleWorkflow(name="My Pipeline")
workflow.add_step(AnalyzerAgent, inputs={"text": "input"})
workflow.add_step(WriterAgent, inputs={"data": "results.AnalyzerAgent.result"})

# Execute
context = workflow.run(input="Hello World")
```

---

## 🏗️ Project Structure

```
base_agent/
├── config.py              # Unified configuration
├── schemas.py             # Data structures & context
├── llm_utils.py           # LLM/VLLM wrapper
├── workflow.py            # Workflow orchestration engine
├── agents/
│   ├── base.py            # Agent base class
│   ├── web_search_agent.py # Web search agent
│   └── __init__.py
├── example.py             # Usage examples
└── test_planning_to_image.py  # Image generation demo
```

---

## 💡 Why Base Agent?

- **🎯 First-Gen Maturity**: Best practices from leading frameworks, better design
- **📝 Configuration over Code**: Less boilerplate, higher productivity
- **🔌 Seamless Extension**: Easily integrate custom models & tools
- **🛡️ Battle-Tested**: Built-in exception handling for production environments

---

## 🔥 Live Demo

```bash
# Run basic examples
python example.py

# Run image generation demo
python test_planning_to_image.py
```

Watch AI **automatically plan and generate images** from text descriptions!

**Example Workflow:**
```
User Request → Planner Agent (LLM) → Optimized Prompt → Image Generator (VLLM) → 🖼️ Image
```

---

## 📚 Documentation

### Built-in Agents

| Agent | Description |
|-------|-------------|
| `BaseAgent` | Base class for all agents |
| `WebSearchAgent` | Web search using OpenAI's search tool |
| `SimpleWebSearchAgent` | Simplified web search agent |
| `DashScopeSearchAgent` | Web search using Alibaba Cloud DashScope (China-friendly) |
| `SimpleDashScopeSearchAgent` | Simplified DashScope search agent |

### Workflow Engine

| Component | Description |
|-----------|-------------|
| `WorkflowEngine` | Base class for custom workflows |
| `SimpleWorkflow` | Quick linear workflow builder |
| `run_two_agent_workflow()` | Helper for two-agent coordination |

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

**Base Agent Framework** — Building AI applications is as easy as stacking blocks 🧱

*The future is here, waiting for your creativity.*

---

<p align="center">
  ⭐ Star us on GitHub — it motivates us a lot! +v phillfei
</p>
