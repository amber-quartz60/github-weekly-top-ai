# GitHub 本周 Top 10 AI 工具

[![Weekly Update](https://github.com/amber-quartz60/github-weekly-top-ai/actions/workflows/update.yml/badge.svg)](https://github.com/amber-quartz60/github-weekly-top-ai/actions/workflows/update.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

每周自动收集 **GitHub Trending（Weekly）** 中上升最快的 AI 相关开源项目，按本周新增 Star 数筛选出 Top 10，帮助快速了解社区正在关注什么。

> GitHub 没有官方的「AI 分类榜单」，本榜单从 GitHub Trending Weekly 全站榜单出发，通过关键词与仓库 Topics 过滤掉非 AI 项目后，按「本周新增 Stars」排序取前十。
>
> 每周一 UTC 00:00 自动运行：**当周结果替换本 README**，同时把上周 README 按日期备份到 [`archive/`](archive)。

## 📊 本周 Top 10（2026-12-17）

<!-- TOP10:START -->
_数据抓取时间：2026-12-17（UTC） · 来源：[GitHub Trending · Weekly](https://github.com/trending?since=weekly)_

| # | 项目 | 本周新增 ⭐ | 总 Stars | 语言 | 简介（中文） |
| :-: | --- | ---: | ---: | --- | --- |
| 1 | [**hindsightai/hindsight**](https://github.com/hindsightai/hindsight) | +7,890 | 74,445 | Python | Hindsight：智能体记忆可以学习 |
| 2 | [**BitterSecurity/Decepticon**](https://github.com/BitterSecurity/Decepticon) | +7,756 | 18,826 | Python | 红队自主黑客智能体 |
| 3 | [**DietrichGebert/ponytail**](https://github.com/DietrichGebert/ponytail) | +7,014 | 215,220 | JavaScript | 让你的 AI 智能体像房间里最懒的高级开发人员一样思考。最好的代码是你从未编写过的代码。 |
| 4 | [**magnitudedev/magnitude**](https://github.com/magnitudedev/magnitude) | +6,972 | 21,602 | Rust | 开源推理引擎，可将模型分布在 GPU、RAM 和 SSD 上，以便它们可以在日常 Mac 和 PC 上运行。适用于 Apple Silicon、NVIDIA、AMD、Intel 或仅 CPU。 |
| 5 | [**mksglu/context-mode**](https://github.com/mksglu/context-mode) | +6,499 | 42,052 | JavaScript | 免费的本地插件，可将工具输出保留在编码智能体的上下文窗口之外。沙箱和 SQLite FTS5 搜索，上下文字节数减少 99%。可与 Claude Code、Codex、Pi、OMP、OpenCode、Gemini CLI、Copilot CLI 和另外 4 个智能体配合使用。零遥测。 |
| 6 | [**langbot-app/LangBot**](https://github.com/langbot-app/LangBot) | +5,035 | 25,532 | Python | 在你的聊天中工作的 AI 智能体 - 让人工智能参与对话里干活 / Workflow、Agent、Knowledge、Plugins / Bots for Discord / Slack / LINE / Telegram /WeChat(企业微信、企微智能机器人、公众号) / 飞书 / 钉钉 / QQ / WhatsApp / Matrix e.g.与 ChatGPT(GPT Astra)、DeepSeek、Dify、n8n、Langflow、Coze、Claude、Gemini、GLM、Ollama、SiliconFlow、Kimi、openclaw / hermes agent、Multica 集成 |
| 7 | [**NousResearch/hermes-agent**](https://github.com/NousResearch/hermes-agent) | +4,237 | 273,828 | Python | 与您共同成长的智能体 |
| 8 | [**koala73/worldmonitor**](https://github.com/koala73/worldmonitor) | +3,507 | 95,365 | TypeScript | 开源实时全球情报仪表板、REST API 和 MCP 服务器 — 实时地缘政治、冲突、运输瓶颈、市场和国家风险。 |
| 9 | [**jesdga95/basalt**](https://github.com/jesdga95/basalt) | +2,714 | 7,935 | C++ | 针对 NVIDIA Blackwell 优化的本地推理引擎 |
| 10 | [**shanraisshan/claude-code-best-practice**](https://github.com/shanraisshan/claude-code-best-practice) | +1,319 | 72,185 | HTML | 从 Vibe Coding 到智能体工程 - 实践使 Claude 变得完美 |
<!-- TOP10:END -->

> 简介由脚本自动翻译为中文，可能存在偏差；原始英文简介保存在 `data/` 快照的 `description` 字段中，中文译文保存在 `description_zh` 字段中。

## 🔍 本周看点

<!-- HIGHLIGHTS:START -->
- **榜首**：[**hindsightai/hindsight**](https://github.com/hindsightai/hindsight) 本周新增 +7,890 Stars — Hindsight：智能体记忆可以学习
- **前十合计**：本周共新增 **+52,943** Stars，入榜项目以 Python（4 个）、JavaScript（2 个）为主。
- **总 Stars 最高**：**NousResearch/hermes-agent**（273,828 Stars）。
<!-- HIGHLIGHTS:END -->

## 🗃 历史备份

- 完整归档索引：[`archive/README.md`](archive/README.md)
- 每周 README 快照：`archive/YYYY-MM-DD.md`
- 每周结构化数据：`data/YYYY-MM-DD.json`

## 🗂 目录结构

```text
.
├── README.md                  # 本文件（始终展示本周 Top 10）
├── data/                      # 每周 JSON 快照（排名、Star、Topics、License 等）
├── archive/                   # 每周 README 按日期备份 + 归档索引
├── scripts/
│   └── fetch_trending.py      # 抓取 → 过滤 → 排名 → 翻译 → 备份上周 → 替换 README
└── .github/workflows/
    └── update.yml             # 每周一 UTC 00:00 自动运行并提交
```

## ⚙️ 工作原理

1. 抓取 GitHub Trending 周榜页面（`https://github.com/trending?since=weekly`）。
2. 结合描述、仓库名与 Topics，通过 AI 关键词过滤出 AI 相关项目。
3. 调用 GitHub REST API 补全总 Star、License、Topics 等信息。
4. 按本周新增 Star 排序取 Top 10。
5. **翻译简介**：通过公开翻译接口自动将 Top 10 项目的简介翻译为中文（优先 Google Translate，失败时切换备用接口或回退为原文）；原始简介保留在 JSON 快照的 `description` 字段，中文译文保存在 `description_zh` 字段。
6. **备份上周**：将当前 README 按其日期保存到 `archive/YYYY-MM-DD.md`。
7. **替换本周**：重写 `README.md` 中的 Top 10 表格、日期标题与本周看点。
8. 写入 `data/YYYY-MM-DD.json`、归档本周 `archive/YYYY-MM-DD.md` 并刷新归档索引。

## 🚀 本地运行

```bash
export GITHUB_TOKEN=ghp_xxx   # 可选，未设置时使用匿名 API（有速率限制）
python3 scripts/fetch_trending.py
```

> 运行前请确保 `README.md` 中保留了 `TOP10` / `HIGHLIGHTS` 标记。

## 📄 License

[MIT](LICENSE) © 2026 ROCLE
