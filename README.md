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
python test_planning_to_image.py
```

Watch AI **automatically plan and generate images** from text descriptions!

**Example Workflow:**
```
User Request → Planner Agent (LLM) → Optimized Prompt → Image Generator (VLLM) → 🖼️ Image
```

---

## 📚 Documentation

- [API Reference](docs/api.md) (Coming soon)
- [Examples](examples/) (Coming soon)
- [Best Practices](docs/best_practices.md) (Coming soon)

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
