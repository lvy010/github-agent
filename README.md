# GitHub Agent 🤖

[中文 README](./README.zh-CN.md)

GitHub Agent is an autonomous GitHub research agent. It can analyze any GitHub user or repository with structured research, automated data collection, and interactive Q&A. It decomposes the task, fetches data, validates completeness, then returns clear conclusions and actionable suggestions.

<img width="960" height="640" alt="GitHub Agent Architecture" src="./png/design.png" />

## Overview

GitHub Agent turns complex GitHub research requests into actionable task lists. It automatically collects user/repo data (profile, stars, languages, contributors, README, etc.), continuously checks completeness, and outputs reliable, reusable research results.

**Key Capabilities:**
- **Task decomposition**: break queries into executable steps
- **Autonomous execution**: choose appropriate GitHub data APIs and fetch data
- **Self-validation**: detect missing data and prompt for missing info or retry
- **Repo/User profiling**: summarize key metrics and insights
- **Safety guardrails**: limit steps/loops to avoid runaway execution
- **Conversational follow-ups**: keep context and goals for multi-turn work
- **Search & insights**: built-in search/topic/Issue/PR analysis commands

## Prerequisites

- Python 3.9+
- OpenAI API Key
- GitHub API Token (recommended for rate limits/permissions)
- Tavily API Key (optional, for web search)

## Installation

1) Clone the repo:
```bash
git clone https://github.com/your-org/github-agent.git
cd github-agent
```

2) Install dependencies:
```bash
pip install -r requirements.txt
```

3) Configure environment variables:
```bash
# Copy example env file
cp .env.example .env

# Edit .env and fill keys
# OPENAI_API_KEY=your-openai-api-key
# GITHUB_TOKEN=your-github-token
# TAVILY_API_KEY=your-tavily-api-key
```

## Usage

Interactive mode (recommended):
```bash
python -m github_agent start
```

Demo (Ink UI):

<img width="960" alt="GitHub Agent Demo" src="./png/example.gif" />

Single query:
```bash
python -m github_agent query "帮我调研 GitHub 用户 XXXXX 的技术风格"
```

## Ink Terminal UI (Bun + React + Ink)

This mode uses Bun/Ink as the frontend and Python as the backend API.

1) Start the backend API:
```bash
python -m github_agent serve --host 127.0.0.1 --port 8910
```

2) Start the Ink UI (another terminal):
```bash
cd ui
bun install
bun start
```

Optional: custom API URL
```bash
GITHUB_AGENT_API=http://127.0.0.1:8910 bun start
```

Built-in commands:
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

## Example Queries

- “分析 @torvalds 的开源贡献重点与技术偏好”
- “对仓库 torvalds/linux 做一个维护者视角的调研报告”
- “评估 @octocat 可能擅长的技术栈与领域”
- “总结仓库 openai/openai-python 的核心功能与开发节奏”
- “分析 torvalds/linux 的 Issues 与 PR 处理节奏”
- “搜索 topic:agent 的高星仓库并对比定位”

GitHub Agent will:
1. 识别目标用户或仓库
2. 拉取必要的 GitHub 数据
3. 完成结构化分析与验证
4. 生成可读、可操作的调研结论

## Architecture

GitHub Agent uses a multi-agent architecture:

- **Planning Agent**: problem decomposition and task planning
- **Action Agent**: data fetching and tool execution
- **Validation Agent**: data completeness checks
- **Answer Agent**: final summary, insights, and recommendations

## Tech Stack

- **Language**: Python
- **CLI**: Typer + Rich
- **Data**: GitHub REST API
- **LLM**: OpenAI (optional)
- **Config**: python-dotenv

## Switch Models

In interactive mode:
```
/model gpt-4.1-mini
```

Or via environment variables:
```
GITHUB_AGENT_MODEL=gpt-4.1-mini
GITHUB_AGENT_PROVIDER=openai
```

## Contributing

1. Fork the repo
2. Create a branch
3. Commit your changes
4. Open a Pull Request

**Tip**: Keep PRs small and focused for faster review and merge.

## License

MIT License

