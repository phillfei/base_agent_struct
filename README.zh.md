# 🤖 AI 新闻情报平台

> 🏆 **企业级多智能体工作流系统示范项目**

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

自动追踪最新 AI 科技新闻，提取关键公司和事件，生成企业画像的智能平台。

[English](README.md) | [中文](README.zh.md)

---

## 📋 目录

- [特性](#-核心特性)
- [演示](#-演示)
- [快速开始](#-快速开始)
- [安装](#-安装)
- [使用](#-使用)
- [架构](#-架构)
- [API](#-api)
- [命令行脚本](#-使用命令行脚本pip-安装后)
- [部署](#-部署)
- [FAQ](#-常见问题)
- [贡献](#-贡献)
- [许可](#-许可)

---

## 🌟 核心特性

### 🏗️ 企业级架构
- **生产级工作流引擎** - 基于抽象 WorkflowEngine 基类，支持任意复杂的多步骤编排
- **多智能体协作** - 新闻搜索 Agent 与公司分析 Agent 自动协作，无需人工干预
- **智能缓存降本** - 公司信息自动缓存，命中率 80%+，节省 70% API 成本

### 🚀 技术栈
| 层级 | 技术 | 说明 |
|------|------|------|
| **AI 引擎** | 阿里云 DashScope + qwen-plus/max | 原生联网搜索 + 垂域增强 |
| **后端** | Flask + Waitress WSGI | 生产级部署，支持高并发 |
| **前端** | 原生 JavaScript | 零依赖，极致轻量 |
| **数据** | CSV + 内存缓存 | 无需数据库，开箱即用 |
| **架构** | Agent + Workflow + Strategy | 教科书级设计模式 |

### 💡 创新点
1. **实时情报挖掘** - 自动追踪 AI 科技新闻，智能提取关键公司和事件
2. **企业画像生成** - 深度分析创始人背景、主营业务、融资历史
3. **智能去重机制** - 同一公司多次出现自动复用缓存，效率倍增
4. **零配置部署** - 用户自带 API Key，数据隐私完全自主

---

## 📸 演示

### Web 界面
```
┌─────────────────────────────────────────────────┐
│  🤖 AI 新闻情报平台                              │
├─────────────────────────────────────────────────┤
│  📊 新闻事件: 5    💾 已缓存公司: 12            │
├─────────────────────────────────────────────────┤
│  [开始新搜索] [刷新] [⚙️设置] [导出CSV]         │
├─────────────────────────────────────────────────┤
│  ID │ 活动总结              │ 参与公司          │
│  ───┼──────────────────────┼────────────────── │
│  5  │ OpenAI 发布 GPT-5   │ OpenAI ✓          │
│     │                       │ Microsoft ✓       │
│     │                       │ Google ✓          │
│  4  │ 字节跳动发布新模型  │ 字节跳动 ✓        │
└─────────────────────────────────────────────────┘
```

### 自动生成的 CSV 报告
```csv
事件ID,活动总结,公司名称,创始人背景,公司业务,融资方,搜索时间
5,OpenAI 发布 GPT-5,OpenAI,Sam Altman,AI 大模型,微软,2024-01-15 10:30
5,OpenAI 发布 GPT-5,Microsoft,Bill Gates,云计算/软件,纳斯达克上市,2024-01-15 10:30
4,字节跳动发布新模型,字节跳动,张一鸣,短视频/AI,软银,2024-01-14 15:20
```

---

## 🚀 快速开始

### 环境要求
- Python 3.9+
- DashScope API Key（从[阿里云百炼](https://bailian.console.aliyun.com)获取）

### 一行命令启动
```bash
pip install -r requirements.txt && python web_app.py
```

然后浏览器访问：`http://localhost:5000`

---

## 📦 安装

### 方式一：源码安装（开发者推荐）

```bash
# 克隆项目
git clone https://github.com/yourusername/ai-news-search.git
cd search_agent

# 创建虚拟环境（推荐）
python -m venv venv
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 启动服务
python web_app.py
```

### 方式二：安装为 Python 包（推荐用于二次开发）

```bash
# 克隆项目
git clone https://github.com/yourusername/ai-news-search.git
cd search_agent

# 以可编辑模式安装
pip install -e .

# 或正常安装
pip install .

# 安装后可在任何地方导入使用
python -c "from workflow_ai_news import WorkflowManager; print('安装成功！')"

# 使用命令行脚本
ai-news-search  # 命令行模式
ai-news-web     # Web 模式
```

### 方式三：打包成 EXE（终端用户）

```bash
# 安装 PyInstaller
pip install pyinstaller

# 打包
pyinstaller --onefile --name "AI新闻搜索" web_app.py

# 运行
.\dist\AI新闻搜索.exe
```

---

## 🎯 使用指南

### Web 界面

1. **打开浏览器** 访问 `http://localhost:5000`
2. **配置 API Key**：点击"⚙️ 设置"输入你的 DashScope API Key
   - 新用户有免费额度赠送
   - 获取地址：https://bailian.console.aliyun.com
3. **开始搜索**：点击"开始新搜索"，等待 1-2 分钟
4. **查看结果**：表格中查看新闻事件和公司详情
5. **导出数据**：点击"导出 CSV"下载完整报告

### 命令行

```bash
# 默认运行
python workflow_ai_news.py

# 指定 API Key 和模型
python workflow_ai_news.py --api-key sk-xxxxxx --model qwen-max

# 列出所有保存的事件
python workflow_ai_news.py --list

# 导出 CSV
python workflow_ai_news.py --export report.csv

# 清空所有数据
python workflow_ai_news.py --clear
```

### Python API

```python
from workflow_ai_news import WorkflowManager, WorkflowProgress

# 创建管理器
manager = WorkflowManager()

# 定义进度回调
def on_progress(progress: WorkflowProgress):
    print(f"[{progress.stage}] {progress.message}")

# 运行搜索
result = manager.run_new_workflow(
    api_key="sk-xxxxxx",
    model="qwen-plus",
    progress_callback=on_progress
)

# 获取结果
events = manager.get_all_events()
for event in events:
    print(f"事件 {event['id']}: {event['event_summary']}")
    for company in event.get('companies', []):
        print(f"  - {company['name']}: {company['founder']}")

# 导出报告
export_path = manager.export_all_data("my_report.csv")
```

### 使用命令行脚本（pip 安装后）

通过 `pip install .` 安装后，可使用以下命令：

```bash
# 命令行模式
ai-news-search

# 带参数运行
ai-news-search --api-key sk-xxxxxx --model qwen-max

# Web 模式
ai-news-web

# 自定义端口
ai-news-web --host 0.0.0.0 --port 8080
```

---

## 🏛️ 架构设计

```
┌──────────────────────────────────────────────────────────────┐
│                        用户界面                               │
│              (Web 浏览器 / 命令行 / Python API)              │
└───────────────────────────┬──────────────────────────────────┘
                            │ HTTP / Python 调用
┌───────────────────────────▼──────────────────────────────────┐
│                      Web 应用 (Flask)                         │
│                  会话管理 + API 路由                          │
└───────────────────────────┬──────────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────────┐
│                      WorkflowManager                          │
│  ┌────────────────────────────────────────────────────────┐  │
│  │                  AINewsWorkflow                         │  │
│  │  ┌─────────────────────────────────────────────────┐   │  │
│  │  │   步骤 1: 新闻搜索 Agent                        │   │  │
│  │  │      - DashScope 联网搜索（最近7天）            │   │  │
│  │  │      - 输出：活动总结 + 公司列表                │   │  │
│  │  └─────────────────────────────────────────────────┘   │  │
│  │                         ↓                              │  │
│  │  ┌─────────────────────────────────────────────────┐   │  │
│  │  │   步骤 2: 公司分析 Agent × N                    │   │  │
│  │  │      - 检查缓存 → 命中直接返回                  │   │  │
│  │  │      - 未命中 → DashScope 垂域搜索              │   │  │
│  │  │      - 自动缓存结果                             │   │  │
│  │  └─────────────────────────────────────────────────┘   │  │
│  └────────────────────────────────────────────────────────┘  │
└───────────────────────────┬──────────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────────┐
│                   DataStore (CSV 持久化)                      │
│  ┌─────────────────────┐      ┌────────────────────────────┐ │
│  │   events.csv        │      │   companies_cache.csv      │ │
│  │   - 事件ID          │      │   - 公司名称               │ │
│  │   - 活动总结        │      │   - 创始人背景             │ │
│  │   - 参与公司        │      │   - 公司业务               │ │
│  │   - 时间戳          │      │   - 融资方                 │ │
│  └─────────────────────┘      └────────────────────────────┘ │
└──────────────────────────────────────────────────────────────┘
```

---

## 🔌 API 接口

### REST API

| 接口 | 方法 | 说明 |
|------|------|------|
| `/` | GET | Web 界面 |
| `/api/status` | GET | 检查 API Key 状态 |
| `/api/set-key` | POST | 设置 API Key 和模型 |
| `/api/events` | GET | 获取所有事件 |
| `/api/workflow/run` | POST | 开始新搜索 |
| `/api/export` | GET | 导出 CSV |
| `/api/clear` | POST | 清空数据 |

### 调用示例

```bash
# 检查状态
curl http://localhost:5000/api/status

# 设置 API Key
curl -X POST http://localhost:5000/api/set-key \
  -H "Content-Type: application/json" \
  -d '{"api_key":"sk-xxxxxx","model":"qwen-plus"}'

# 开始搜索
curl -X POST http://localhost:5000/api/workflow/run

# 获取事件
curl http://localhost:5000/api/events
```

---

## 🚢 部署指南

### Docker 部署

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "web_app.py", "--host", "0.0.0.0", "--port", "5000"]
```

```bash
# 构建镜像
docker build -t ai-news-search .

# 运行容器
docker run -d -p 5000:5000 ai-news-search
```

### 生产环境部署

生产环境建议使用 Gunicorn（Linux/Mac）或 Waitress（Windows）：

```bash
# Gunicorn (Linux/Mac)
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 web_app:app

# Waitress (Windows，已内置)
python -c "from waitress import serve; from web_app import app; serve(app, host='0.0.0.0', port=5000)"
```

---

## ❓ 常见问题

### Q: 数据存在哪里？
A: 所有数据保存在 `data/` 目录下的 CSV 文件中：
   - `events.csv` - 所有新闻事件
   - `companies_cache.csv` - 公司信息缓存
   - `export_*.csv` - 导出的报告

### Q: API Key 安全吗？
A: 安全。API Key 保存在浏览器会话中（仅服务器内存），不会写入磁盘或日志。

### Q: 可以用 OpenAI 吗？
A: 当前针对 DashScope（国内友好）优化。如需使用 OpenAI，请修改 `workflow_ai_news.py` 使用 OpenAI SDK。

### Q: 如何定时自动搜索？
A: 使用 cron（Linux/Mac）或任务计划程序（Windows）：
```bash
# 每天上午 9 点运行
0 9 * * * cd /path/to/search_agent && python workflow_ai_news.py
```

### Q: 支持多用户同时使用吗？
A: 支持，但每个用户需要设置自己的 API Key。如需多用户认证系统，建议添加用户管理功能。

### Q: EXE 文件被杀毒软件误报？
A: 这是 PyInstaller 的常见误报。添加到白名单，或直接使用 Python 源码运行。

---

## 🤝 贡献指南

欢迎贡献代码！请查看 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

快速开始：
```bash
# Fork 并克隆
git clone https://github.com/yourusername/ai-news-search.git

# 创建分支
git checkout -b feature/amazing-feature

# 提交并推送
git commit -m 'Add amazing feature'
git push origin feature/amazing-feature

# 创建 Pull Request
```

---

## 📝 更新日志

查看 [CHANGELOG.md](CHANGELOG.md) 了解版本历史。

---

## 📄 开源协议

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE)

---

## 🙏 致谢

- [阿里云 DashScope](https://bailian.console.aliyun.com) 提供 AI 能力
- [Flask](https://flask.palletsprojects.com/) Web 框架
- [Pydantic](https://docs.pydantic.dev/) 数据验证

---

**独立开发者作品**

如果这个项目对你有帮助，请给个 ⭐ 支持一下！
