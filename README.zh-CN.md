# GitHub Agent 🤖

[English README](./README.md)

GitHub Agent 是一个自主 GitHub 调研代理，能够对任意 GitHub 用户或仓库进行结构化调研、自动化分析与交互式问答。它会先拆解问题、抓取数据、验证完整性，再给出清晰的结论与行动建议。

<img width="960" height="640" alt="GitHub Agent Architecture" src="./png/design.png" />

## Overview

GitHub Agent 将复杂的 GitHub 调研问题转化为可执行的任务清单，并自动获取用户/仓库数据（profile、stars、languages、contributors、README 等），持续自检与迭代，最终给出可信、可复用的调研结果。

**Key Capabilities:**
- **智能任务拆解**：自动把问题分解为可执行步骤
- **自主执行**：选择合适的 GitHub 数据接口并完成抓取
- **自我校验**：检测数据缺口并提示补充或重试
- **仓库/用户画像**：自动整理关键指标与画像
- **安全机制**：限制步骤与循环，避免失控执行
- **连续对话追问**：保留上下文与目标，支持多轮追踪
- **搜索与洞察**：内置搜索/话题/Issue/PR 分析命令

## Prerequisites

- Python 3.9+
- OpenAI API Key
- GitHub API Token（建议，用于提升速率与权限）
- Tavily API Key（可选，用于网页检索辅助）

## 安装

1) 克隆仓库：
```bash
git clone https://github.com/your-org/github-agent.git
cd github-agent
```

2) 安装依赖：
```bash
pip install -r requirements.txt
```

3) 配置环境变量：
```bash
# 复制示例环境文件
cp .env.example .env

# 编辑 .env 填写 Key
# OPENAI_API_KEY=your-openai-api-key
# GITHUB_TOKEN=your-github-token
# TAVILY_API_KEY=your-tavily-api-key
```

## 使用方法

交互模式（推荐）：
```bash
python -m github_agent start
```

演示效果（Ink UI）：

<img width="960" alt="GitHub Agent Demo" src="./png/example.gif" />

单次查询：
```bash
python -m github_agent query "帮我调研 GitHub 用户 XXXXX 的技术风格"
```

## Ink 终端 UI（Bun + React + Ink）

此模式使用 Bun/Ink 作为前端，Python 作为后端 API。

1) 启动后端 API：
```bash
python -m github_agent serve --host 127.0.0.1 --port 8910
```

2) 启动 Ink UI（另一个终端）：
```bash
cd ui
bun install
bun start
```

可选：自定义 API 地址
```bash
GITHUB_AGENT_API=http://127.0.0.1:8910 bun start
```

内置命令：
```
/user <username>         设置当前用户目标
/repo <owner>/<repo>     设置当前仓库目标
/search <query>          搜索仓库
/topic <topic>           按话题搜索仓库
/issues <owner>/<repo> [state]   查看仓库 Issues
/prs <owner>/<repo> [state]      查看仓库 PRs
/context                查看最近对话
/clear                  清空会话上下文
/exit                   退出
```

## 示例查询

- “分析 @torvalds 的开源贡献重点与技术偏好”
- “对仓库 torvalds/linux 做一个维护者视角的调研报告”
- “评估 @octocat 可能擅长的技术栈与领域”
- “总结仓库 openai/openai-python 的核心功能与开发节奏”
- “分析 torvalds/linux 的 Issues 与 PR 处理节奏”
- “搜索 topic:agent 的高星仓库并对比定位”

GitHub Agent 将自动：
1. 识别目标用户或仓库
2. 拉取必要的 GitHub 数据
3. 完成结构化分析与验证
4. 生成可读、可操作的调研结论

## Architecture

GitHub Agent 使用多代理架构：

- **Planning Agent**：问题拆解与任务规划
- **Action Agent**：数据抓取与工具执行
- **Validation Agent**：数据完整性与任务校验
- **Answer Agent**：输出总结、洞察与建议

## Tech Stack

- **语言**：Python
- **CLI**：Typer + Rich
- **数据抓取**：GitHub REST API
- **LLM**：OpenAI（可选）
- **配置管理**：python-dotenv

## 切换模型

在交互模式中使用：
```
/model gpt-4.1-mini
```

或通过环境变量：
```
GITHUB_AGENT_MODEL=gpt-4.1-mini
GITHUB_AGENT_PROVIDER=openai
```

## 如何贡献

1. Fork 仓库
2. 创建分支
3. 提交改动
4. 发起 Pull Request

**提示**：保持 PR 小而清晰，便于快速 review 和合并。

## License

MIT License

