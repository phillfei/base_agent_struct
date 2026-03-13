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
python test_planning_to_image.py
```

观看 AI **自动规划并生成图像** 的完整工作流！

**工作流示例：**
```
用户需求 → 规划 Agent (LLM) → 优化提示词 → 图像生成 (VLLM) → 🖼️ 图片
```

---

## 📚 文档

- [API 文档](docs/api.md)（即将推出）
- [示例集](examples/)（即将推出）
- [最佳实践](docs/best_practices.md)（即将推出）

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
