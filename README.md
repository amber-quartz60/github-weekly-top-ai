# GitHub 本周 Top 10 AI 工具

[![Weekly Update](https://github.com/amber-quartz60/github-weekly-top-ai/actions/workflows/update.yml/badge.svg)](https://github.com/amber-quartz60/github-weekly-top-ai/actions/workflows/update.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

每周自动收集 **GitHub Trending（Weekly）** 中上升最快的 AI 相关开源项目，按本周新增 Star 数筛选出 Top 10，帮助快速了解社区正在关注什么。

> GitHub 没有官方的「AI 分类榜单」，本榜单从 GitHub Trending Weekly 全站榜单出发，通过关键词与仓库 Topics 过滤掉非 AI 项目后，按「本周新增 Stars」排序取前十。每周一 UTC 00:00 自动更新，历史数据保存在 [`data/`](data) 目录。

## 📊 本周 Top 10（2026-12-17）

<!-- TOP10:START -->
_数据抓取时间：2026-12-17（UTC） · 来源：[GitHub Trending · Weekly](https://github.com/trending?since=weekly)_

| # | 项目 | 本周新增 ⭐ | 总 Stars | 语言 | 简介 |
| :-: | --- | ---: | ---: | --- | --- |
| 1 | [**hindsightai/hindsight**](https://github.com/hindsightai/hindsight) | +7,890 | 74,437 | Python | Hindsight: Agent Memory That Learns |
| 2 | [**BitterSecurity/Decepticon**](https://github.com/BitterSecurity/Decepticon) | +7,756 | 18,804 | Python | Autonomous Hacking Agent for Red Team |
| 3 | [**DietrichGebert/ponytail**](https://github.com/DietrichGebert/ponytail) | +7,014 | 215,214 | JavaScript | Makes your AI agent think like the laziest senior dev in the room. The best code is the code you never wrote. |
| 4 | [**magnitudedev/magnitude**](https://github.com/magnitudedev/magnitude) | +6,972 | 21,596 | Rust | Open source inference engine that spreads models across your GPU, RAM, and SSD so they run on everyday Macs and PCs. Works on Apple Silicon, NVIDIA, AMD, Intel, or just a CPU. |
| 5 | [**mksglu/context-mode**](https://github.com/mksglu/context-mode) | +6,499 | 42,046 | JavaScript | Free, local plugin that keeps tool output out of your coding agent's context window. Sandbox and SQLite FTS5 search, 99% fewer bytes in context. Works with Claude Code, Codex, Pi, OMP, OpenCode, Gemini CLI, Copilot CLI and 4 more agents. Zero telemetry. |
| 6 | [**langbot-app/LangBot**](https://github.com/langbot-app/LangBot) | +5,035 | 25,529 | Python | AI agents that work in your chats - 让 AI 在对话里干活 / Workflow、Agent、Knowledge、Plugins / Bots for Discord / Slack / LINE / Telegram / WeChat(企业微信, 企微智能机器人, 公众号) / 飞书 / 钉钉 / QQ / WhatsApp / Matrix e.g. Integrated with ChatGPT(GPT Astra), DeepSeek, Dify, n8n, Langflow, Coze, Claude, Gemini, GLM, Ollama, SiliconFlow, Kimi, openclaw / hermes agent, Multica |
| 7 | [**NousResearch/hermes-agent**](https://github.com/NousResearch/hermes-agent) | +4,237 | 273,825 | Python | The agent that grows with you |
| 8 | [**koala73/worldmonitor**](https://github.com/koala73/worldmonitor) | +3,507 | 95,364 | TypeScript | Open-source real-time global intelligence dashboard, REST API, and MCP server — live geopolitics, conflicts, shipping chokepoints, markets, and country risk. |
| 9 | [**jesdga95/basalt**](https://github.com/jesdga95/basalt) | +2,714 | 7,927 | C++ | Local inference engine optimized for NVIDIA Blackwell |
| 10 | [**shanraisshan/claude-code-best-practice**](https://github.com/shanraisshan/claude-code-best-practice) | +1,319 | 72,169 | HTML | from vibe coding to agentic engineering - practice makes claude perfect |
<!-- TOP10:END -->

## 🔍 本周看点

- **Agent Memory 成为焦点**：`hindsight` 以「会学习的 Agent 记忆」登顶，说明持久化记忆与经验复用仍是 Agent 落地的核心痛点。
- **本地推理继续升温**：`magnitude`（跨 GPU / 内存 / SSD 的本地推理引擎）与 `basalt`（面向 NVIDIA Blackwell 优化）都在榜单中，个人设备跑模型的需求旺盛。
- **Agent 工程化工具链**：`context-mode` 解决上下文膨胀问题，`ponytail` 用「懒 senior 开发」的思路约束 Agent 少写代码，`claude-code-best-practice` 则沉淀了 Agentic Coding 的实践方法。
- **垂直 Agent 场景**：`Decepticon` 把自主 Agent 用于红队安全测试，`LangBot` 把 Agent 接入主流即时通讯平台，`worldmonitor` 通过 MCP 将实时情报接入 AI 工具。
- **生态趋势**：Claude Code / Codex 等编码 Agent 的插件、Skills、最佳实践类仓库占据多席，围绕编码 Agent 的「周边生态」正在快速成熟。

## 🗂 目录结构

```text
.
├── README.md                  # 本文件（自动更新 Top 10 表格）
├── data/                      # 每周 JSON 快照（排名、Star、Topics、License 等）
├── scripts/
│   └── fetch_trending.py      # 抓取 Trending → 过滤 AI → 生成表格
└── .github/workflows/
    └── update.yml             # 每周一自动运行并提交更新
```

## ⚙️ 工作原理

1. 抓取 GitHub Trending 周榜页面（`https://github.com/trending?since=weekly`）。
2. 结合描述与仓库 Topics/名称，通过 AI 关键词过滤出 AI 相关项目（排除 NSFW 内容）。
3. 调用 GitHub REST API 补全总 Star、License、Topics 等信息。
4. 按本周新增 Star 排序取 Top 10，写入 `README.md` 对应区域并保存 `data/YYYY-MM-DD.json`。

## 🚀 本地运行

```bash
export GITHUB_TOKEN=ghp_xxx   # 可选，未设置时使用匿名 API（有速率限制）
python3 scripts/fetch_trending.py
```

> 运行前请确保 `README.md` 中保留了 `<!-- TOP10:START -->` 与 `<!-- TOP10:END -->` 标记。

## 📄 License

[MIT](LICENSE) © 2026 ROCLE
