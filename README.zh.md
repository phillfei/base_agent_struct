# Base Agent Framework 🚀

**下一代 AI Agent 工作流框架的开山之作**

> 用更少的代码，构建更强大的 AI 应用

[English](README.md) | [简体中文](README.zh.md)

---

## 🌟 项目简介

**Base Agent Framework** 是一个开创性的 AI Agent 工作流框架，专为希望轻松构建生产级 AI 应用的开发者打造。

基于 **CrewAI** 和 **LangChain** 双引擎驱动，Base Agent 重新定义了 Agent 开发体验——**零样板代码、极致灵活、生产就绪**。

---

## ✨ 核心亮点

### 🎯 极简开发体验
- **3 分钟上手**：几行代码即可搭建完整工作流
- **声明式配置**：通过配置定义 Agent，专注业务逻辑
- **智能提示词**：自动处理 JSON 格式、结构化输出

### 🔧 双模式灵活切换
| 模式 | 适用场景 |
|------|----------|
| **文本模式** | 自由对话、创意生成 |
| **固定 JSON 模式** | 结构化数据、严格格式输出 |

### 🎨 全模态支持
- ✅ 文本 LLM（OpenAI/Claude/通义千问等）
- ✅ **网络搜索** - 实时信息检索
- ✅ 图像生成与理解
- ✅ 视频生成（万相等）
- ✅ 多 Agent 协调工作流

### 🚀 生产级特性
- 完善的错误处理与重试机制
- 执行历史追踪与调试支持
- 条件执行与分支逻辑
- 灵活的输入输出映射

---

## 🚀 快速开始

```bash
pip install -r requirements.txt
```

### 基础 Agent

```python
from pydantic import BaseModel, Field
from agents.base import BaseAgent, AgentConfig

# 1. 定义输出结构
class AnalysisOutput(BaseModel):
    summary: str = Field(description="分析摘要")
    score: int = Field(description="置信度评分")

# 2. 创建 Agent
class AnalystAgent(BaseAgent[AnalysisOutput]):
    def __init__(self):
        super().__init__(AgentConfig(
            name="data_analyst",
            role="专业数据分析师",
            goal="提供高质量的数据分析",
            use_json_mode=True,      # 启用固定 JSON 模式
            json_schema=AnalysisOutput,  # 指定输出结构
        ))
    
    def run(self, input_text: str) -> AnalysisOutput:
        return self._call_llm_with_schema(
            schema=self.config.json_schema,
            system_prompt=self.get_system_prompt(),
            user_content=input_text,
        )

# 3. 执行
agent = AnalystAgent()
result = agent.run("分析这份数据: ...")
print(result.summary)
```

### 网络搜索 Agent

#### 方式 1：OpenAI Web Search（国际版）

```python
from agents.web_search_agent import WebSearchAgent, web_search

# 使用 WebSearchAgent 类
agent = WebSearchAgent()
result = agent.run("人工智能最新进展是什么？")
print(result.answer)

# 使用便捷函数
answer = web_search("北京今天天气")
print(answer)
```

#### 方式 2：DashScope Web Search（国内版，无需 VPN）

```python
from agents.dashscope_search_agent import DashScopeSearchAgent, dashscope_search

# 使用 DashScopeSearchAgent 类（带结构化输出）
agent = DashScopeSearchAgent(api_key="你的-dashscope-key")
result = agent.run("中国最新科技新闻")
print(result.answer)
for item in result.search_results:
    print(f"- {item.title}: {item.url}")

# 使用便捷函数
answer = dashscope_search("北京今天天气", api_key="你的-dashscope-key")
print(answer)
```

### 工作流编排

```python
from workflow import SimpleWorkflow
from agents.base import BaseAgent

# 创建工作流
workflow = SimpleWorkflow(name="我的流水线")
workflow.add_step(分析Agent, inputs={"text": "input"})
workflow.add_step(写作Agent, inputs={"data": "results.分析Agent.result"})

# 执行
context = workflow.run(input="Hello World")
```

---

## 🏗️ 项目结构

```
base_agent/
├── config.py              # 统一配置管理
├── schemas.py             # 数据结构与上下文
├── llm_utils.py           # LLM/VLLM 调用封装
├── workflow.py            # 工作流编排引擎
├── agents/
│   ├── base.py            # Agent 基类
│   ├── web_search_agent.py # 网络搜索 Agent
│   └── __init__.py
├── example.py             # 使用示例
└── test_planning_to_image.py  # 图像生成示例
```

---

## 💡 为什么选择 Base Agent？

- **🎯 初代即成熟**：吸取主流框架精华，设计更合理
- **📝 配置优于代码**：减少样板代码，提升开发效率
- **🔌 无缝扩展**：轻松接入自定义模型与工具
- **🛡️ 久经考验**：内置完善的异常处理，生产环境无忧

---

## 🔥 立即体验

```bash
# 运行基础示例
python example.py

# 运行图像生成示例
python test_planning_to_image.py
```

观看 AI **自动规划并生成图像** 的完整工作流！

**工作流示例：**
```
用户需求 → 规划 Agent (LLM) → 优化提示词 → 图像生成 (VLLM) → 🖼️ 图片
```

---

## 📚 文档

### 内置 Agent

| Agent | 说明 |
|-------|------|
| `BaseAgent` | 所有 Agent 的基类 |
| `WebSearchAgent` | 使用 OpenAI 搜索工具的网络搜索 Agent（国际版） |
| `SimpleWebSearchAgent` | 简化版网络搜索 Agent |
| `DashScopeSearchAgent` | 使用阿里云 DashScope 的网络搜索 Agent（国内版，无需 VPN） |
| `SimpleDashScopeSearchAgent` | 简化版 DashScope 搜索 Agent |

### 工作流引擎

| 组件 | 说明 |
|------|------|
| `WorkflowEngine` | 自定义工作流的基类 |
| `SimpleWorkflow` | 快速线性工作流构建器 |
| `run_two_agent_workflow()` | 双 Agent 协调辅助函数 |

---

## 🤝 参与贡献

欢迎提交 Issue 和 Pull Request！

---

## 📄 开源协议

本项目基于 MIT 协议开源 - 详见 [LICENSE](LICENSE) 文件。

---

**Base Agent Framework** —— 让 AI 应用开发，像搭积木一样简单 🧱

*未来已来，只差你的创意。*

---

<p align="center">
  ⭐ 在 GitHub 上给我们点颗星星，这对我们是莫大的鼓励！欢迎添加微信 phillfei
</p>
