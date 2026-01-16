---
layout: center
highlighter: shiki
css: unocss
colorSchema: dark
transition: fade-out
title: 'GitHub Agent：自主 GitHub 调研代理'
exportFilename: GitHub-Agent-Autonomous-GitHub-Research
lineNumbers: false
drawings:
  persist: false
mdc: true
clicks: 0
preload: false
glowSeed: 233
routerMode: hash
---

<div translate-x--20 translate-y-10>

<h1>
GitHub Agent<br />
自主 GitHub 调研代理
</h1>

AI 驱动的开源仓库与开发者调研工具

<div class="mt-6 text-sm opacity-70">
演讲者：lvy010 · 版本：v0.2.0
</div>

</div>

<style>
@import './style.css';
</style>

---
layout: intro
class: px-35
---

<div flex items-center gap-3>
  <div
    v-click="1"
    :class="$clicks < 1 ? 'translate-x--5 opacity-0' : 'translate-x-0 opacity-100'"
    flex flex-col items-start transition duration-500 ease-in-out min-w-60
  >
    <img src="https://avatars.githubusercontent.com/u/9919?v=4" w-40 h-40 rounded-full object-cover mb-5>
    <span font-semibold text-3xl>lvy010</span>
    <div>
      <div>
        <span class="opacity-70">Open Source Builder</span>
      </div>
      <div text-sm flex items-center gap-2 mt-4>
        <div i-ri:github-fill /><span underline decoration-dashed font-mono decoration-zinc-300>lvy010</span>
      </div>
    </div>
  </div>
  <div flex-1 />
  <div flex flex-col gap-8>
    <div mb-4 v-click="2">
      <div mb-4 text-zinc-400>
        <span>项目关键词</span>
      </div>
      <div
        flex flex-wrap items-start content-start gap-4 transition duration-500 ease-in-out
        :class="$clicks < 2 ? 'translate-y-5' : 'translate-y-0'"
      >
        <div flex items-center gap-2 text-2xl w-fit h-fit>
          <div i-carbon:code inline-block /> Repo
          <span underline decoration-dashed font-mono text-base>
            github.com/lvy010/github-agent
          </span>
        </div>
        <div flex items-center gap-2 text-2xl w-fit h-fit>
          <div i-carbon:ai-status inline-block /> AI Agent
        </div>
        <div flex items-center gap-2 text-2xl w-fit h-fit>
          <div i-carbon:logo-github inline-block /> GitHub
        </div>
        <div flex items-center gap-2 text-2xl w-fit h-fit>
          <div i-carbon:terminal inline-block /> CLI
        </div>
        <div flex items-center gap-2 text-2xl w-fit h-fit>
          <div i-carbon:application-web inline-block /> Ink UI
        </div>
      </div>
    </div>
    <div v-click="3">
      <div mb-4 text-zinc-400>
        <span>适用人群</span>
      </div>
      <div
        flex flex-wrap items-start content-start gap-4 transition duration-500 ease-in-out
        :class="$clicks < 3 ? 'translate-y-5' : 'translate-y-0'"
      >
        <div flex items-center gap-2 text-2xl w-fit h-fit>
          <div i-carbon:code inline-block /> 工程师
        </div>
        <div flex items-center gap-2 text-2xl w-fit h-fit>
          <div i-carbon:product inline-block /> 产品/PM
        </div>
        <div flex items-center gap-2 text-2xl w-fit h-fit>
          <div i-carbon:chart-multitype inline-block /> 研究与分析
        </div>
      </div>
    </div>
  </div>
</div>

---
class: py-10 text-center
---

<h1 font-rounded>
痛点
</h1>

手工调研太慢、结论不一致、难以复用

<div class="mt-8 text-xl opacity-80">
GitHub Agent 把调研流程标准化
</div>

---
class: py-10
---

# 一句话介绍

给我一个 GitHub 用户或仓库，
自动拆解问题、抓取数据、验证结果、输出结论。

---
class: py-10
---

# 目标与价值

<div grid="~ cols-2 gap-6" class="mt-6">
  <div class="border border-zinc-700/60 rounded-lg p-4">
    <div text-lg font-bold mb-2>效率</div>
    <div class="opacity-70">分钟级完成仓库画像与评估</div>
  </div>
  <div class="border border-zinc-700/60 rounded-lg p-4">
    <div text-lg font-bold mb-2>一致性</div>
    <div class="opacity-70">结构化输出、可对比、可复用</div>
  </div>
  <div class="border border-zinc-700/60 rounded-lg p-4">
    <div text-lg font-bold mb-2>可扩展</div>
    <div class="opacity-70">代理式架构，方便插件化</div>
  </div>
  <div class="border border-zinc-700/60 rounded-lg p-4">
    <div text-lg font-bold mb-2>双形态</div>
    <div class="opacity-70">CLI 与 Ink UI 并存</div>
  </div>
</div>

---
class: py-10
---

# 交互体验（CLI / Ink）

**CLI**
```bash
python -m github_agent query "调研仓库 shikijs/shiki"
```

**Ink UI**
```bash
python -m github_agent serve --host 127.0.0.1 --port 8910
cd ui && bun start
```

---
class: py-10
---

# 核心能力

- 智能任务拆解（Plan）
- 多数据源抓取（Repo/User/README/Language）
- 质量校验（Validation）
- 结构化结论（Answer）
- 多轮对话追问（Context）

---
class: py-10
---

# 架构总览

```mermaid
flowchart LR
  Q[用户问题] --> P[Planning Agent]
  P --> A[Action Agent]
  A --> V[Validation Agent]
  V --> R[Answer Agent]
  R --> O[结构化输出]
```

---

# 架构图

<img src="../png/design.png" class="w-full rounded-xl" />

---
class: py-10
---

# 技术栈

- 后端：Python + Typer + Requests
- LLM：OpenAI 兼容接口
- 前端：Bun + React + Ink
- 配置：.env + Base URL

---
class: py-10
---

# 输出样式（示例）

- Stars / Forks / Language / Topics
- README 摘要与定位
- 贡献者与协作信号
- 风险提示与行动建议

---
class: py-10
---

# 现场 Demo（建议流程）

1. `/repo shikijs/shiki`
2. `调研这个仓库的定位与亮点`
3. `它适合用在哪些场景？`
4. `风险点有哪些？`

---
class: py-10
---

# Roadmap

- Issues/PR 节奏分析
- 贡献者画像与治理建议
- 趋势分析（stars、release）
- 报告导出（Markdown/PDF）

---
layout: center
class: text-center
---

# Q & A

谢谢！
