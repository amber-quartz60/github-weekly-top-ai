#!/usr/bin/env python3
"""Weekly Top 10 AI tools tracker.

Pipeline:
1. Fetch GitHub Trending (weekly) and filter AI-related repositories.
2. Keep the Top 10 by stars gained this week.
3. Back up the previous week's README to archive/YYYY-MM-DD.md.
4. Replace the dynamic blocks in README.md with this week's data.
5. Save data/YYYY-MM-DD.json, archive/YYYY-MM-DD.md and archive/README.md.

Uses only the Python standard library.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
DATA_DIR = ROOT / "data"
ARCHIVE_DIR = ROOT / "archive"

TRENDING_URL = "https://github.com/trending?since=weekly"
USER_AGENT = "Mozilla/5.0 (compatible; weekly-top-ai-bot/1.0)"

AI_KEYWORDS = [
    r"\bai\b", r"\bllm\b", r"\bagent(s|ic)?\b", r"\bgpt", r"\bclaude\b", r"\bcodex\b",
    r"\bgemini\b", r"\bmcp\b", r"\binference\b", r"\bmodel(s)?\b", r"\bmachine learning\b",
    r"\bdeep learning\b", r"\brag\b", r"\bembedding(s)?\b", r"\bprompt(s|ing)?\b",
    r"\bcopilot\b", r"\bautonomous\b", r"\bneural\b", r"\bdiffusion\b", r"\bfine-?tun",
    r"\btransformer(s)?\b", r"\bchatbot\b", r"\bgenerative\b", r"\bintelligence\b",
    r"智能", r"大模型", r"模型", r"算法", r"对话", r"机器人",
]
BLOCKLIST = [r"\bnsfw\b", r"\bhentai\b", r"\bporn", r"\bxxx\b", r"成人", r"色情"]

DATE_RE = re.compile(r"数据抓取时间：(\d{4}-\d{2}-\d{2})")
HEADING_RE = re.compile(r"(## 📊 本周 Top 10（)\d{4}-\d{2}-\d{2}(）)")


def fetch(url: str, headers: dict[str, str] | None = None) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="replace")


def api_repo(full_name: str, token: str | None) -> dict:
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        return json.loads(fetch(f"https://api.github.com/repos/{full_name}", headers))
    except (urllib.error.HTTPError, urllib.error.URLError, json.JSONDecodeError) as exc:
        print(f"warning: API lookup failed for {full_name}: {exc}", file=sys.stderr)
        return {}


def parse_int(text: str | None) -> int:
    return int(text.replace(",", "")) if text else 0


def parse_trending(html_text: str) -> list[dict]:
    items: list[dict] = []
    for art in re.split(r'<article class="Box-row">', html_text)[1:]:
        m = re.search(r'<h2[^>]*>.*?href="/([^"/]+)/([^"/]+)"', art, re.S)
        if not m:
            continue
        full_name = f"{m.group(1)}/{m.group(2)}"
        desc_m = re.search(r"</h2>\s*<p[^>]*>(.*?)</p>", art, re.S)
        desc = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", desc_m.group(1))).strip()) if desc_m else ""
        week_m = re.search(r"([\d,]+)\s*stars this week", art)
        star_m = re.search(re.escape(full_name) + r'/stargazers".*?>\s*([\d,]+)\s*</a>', art, re.S)
        lang_m = re.search(r'itemprop="programmingLanguage">([^<]+)<', art)
        items.append({
            "repo": full_name,
            "url": f"https://github.com/{full_name}",
            "description": desc,
            "stars_this_week": parse_int(week_m.group(1)) if week_m else 0,
            "stars_total": parse_int(star_m.group(1)) if star_m else 0,
            "language": lang_m.group(1) if lang_m else "Unknown",
        })
    return items


def is_ai_tool(item: dict, meta: dict) -> bool:
    haystack = " ".join([
        item["repo"],
        item["description"],
        " ".join(meta.get("topics") or []),
    ]).lower()
    if any(re.search(p, haystack) for p in BLOCKLIST):
        return False
    return any(re.search(p, haystack) for p in AI_KEYWORDS)


def load_previous_snapshot(date_str: str) -> dict | None:
    if not DATA_DIR.exists():
        return None
    files = sorted(p for p in DATA_DIR.glob("*.json") if p.stem < date_str)
    if not files:
        return None
    try:
        return json.loads(files[-1].read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def build_table(top: list[dict]) -> str:
    lines = [
        "| # | 项目 | 本周新增 ⭐ | 总 Stars | 语言 | 简介 |",
        "| :-: | --- | ---: | ---: | --- | --- |",
    ]
    for i, it in enumerate(top, 1):
        desc = it["description"].replace("|", "\\|") or "—"
        lines.append(
            f"| {i} | [**{it['repo']}**]({it['url']}) | +{it['stars_this_week']:,} | "
            f"{it['stars_total']:,} | {it['language']} | {desc} |"
        )
    return "\n".join(lines)


def build_highlights(top: list[dict], prev: dict | None) -> str:
    total_week = sum(it["stars_this_week"] for it in top)
    leader = top[0]
    langs = Counter(it["language"] for it in top).most_common(2)
    lang_text = "、".join(f"{lang}（{n} 个）" for lang, n in langs)

    lines = [
        f"- **榜首**：[**{leader['repo']}**]({leader['url']}) 本周新增 +{leader['stars_this_week']:,} Stars — {leader['description'] or '—'}",
        f"- **前十合计**：本周共新增 **+{total_week:,}** Stars，入榜项目以 {lang_text}为主。",
        f"- **总 Stars 最高**：**{max(top, key=lambda x: x['stars_total'])['repo']}**（{max(it['stars_total'] for it in top):,} Stars）。",
    ]
    if prev and prev.get("items"):
        prev_repos = {it["repo"] for it in prev["items"]}
        prev_date = prev.get("date", "上周")
        new_repos = [it["repo"] for it in top if it["repo"] not in prev_repos]
        dropped = [it["repo"] for it in prev["items"] if it["repo"] not in {x["repo"] for x in top}]
        if new_repos:
            lines.append(f"- **本周新上榜**（对比 {prev_date}）：" + "、".join(f"[{r}](https://github.com/{r})" for r in new_repos))
        else:
            lines.append(f"- **榜单延续**：与 {prev_date} 相比前十项目全部相同，排名与 Star 有所变化。")
        if dropped:
            lines.append("- **跌出前十**：" + "、".join(f"`{r}`" for r in dropped))
    return "\n".join(lines)


def replace_block(text: str, name: str, content: str) -> str:
    start, end = f"<!-- {name}:START -->", f"<!-- {name}:END -->"
    if start not in text or end not in text:
        raise SystemExit(f"README.md is missing {name} markers")
    block = f"{start}\n{content}\n{end}"
    return re.sub(re.escape(start) + r".*?" + re.escape(end), lambda _: block, text, count=1, flags=re.S)


def write_archive_index() -> None:
    rows = ["| 日期 | 备份文件 | 榜首项目 |", "| --- | --- | --- |"]
    files = sorted(ARCHIVE_DIR.glob("????-??-??.md"), reverse=True)
    for p in files:
        text = p.read_text(encoding="utf-8")
        m = re.search(r"\|\s*1\s*\|\s*\[?\*\*([^*\]|]+)\*\*", text)
        top = m.group(1) if m else "—"
        rows.append(f"| {p.stem} | [archive/{p.name}]({p.name}) | `{top}` |")
    content = "# 历史周榜备份\n\n每周自动归档当周 README，最新一周见仓库根目录 [README.md](../README.md)。\n\n" + "\n".join(rows) + "\n"
    (ARCHIVE_DIR / "README.md").write_text(content, encoding="utf-8")


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN")
    now = dt.datetime.now(dt.timezone.utc)
    date_str = now.strftime("%Y-%m-%d")

    DATA_DIR.mkdir(exist_ok=True)
    ARCHIVE_DIR.mkdir(exist_ok=True)

    # 1. Back up the previous README under its own date before replacing it.
    old_readme = README.read_text(encoding="utf-8")
    old_date_m = DATE_RE.search(old_readme)
    if old_date_m and old_date_m.group(1) != date_str:
        old_date = old_date_m.group(1)
        backup = ARCHIVE_DIR / f"{old_date}.md"
        if not backup.exists():
            backup.write_text(old_readme, encoding="utf-8")
            print(f"archived previous README -> archive/{backup.name}")

    # 2. Fetch and filter trending repositories.
    trending = parse_trending(fetch(TRENDING_URL))
    print(f"parsed {len(trending)} trending repositories")

    candidates: list[dict] = []
    for item in trending:
        meta = api_repo(item["repo"], token)
        if not is_ai_tool(item, meta):
            continue
        license_info = (meta.get("license") or {}).get("spdx_id")
        item.update({
            "description": meta.get("description") or item["description"],
            "stars_total": meta.get("stargazers_count", item["stars_total"]),
            "language": meta.get("language") or item["language"],
            "license": None if license_info in (None, "NOASSERTION") else license_info,
            "topics": meta.get("topics") or [],
            "homepage": meta.get("homepage") or None,
            "created_at": meta.get("created_at"),
            "pushed_at": meta.get("pushed_at"),
        })
        candidates.append(item)

    candidates.sort(key=lambda x: x["stars_this_week"], reverse=True)
    top = candidates[:10]
    if not top:
        raise SystemExit("no AI repositories found in trending list")

    # 3. Save JSON snapshot + update README dynamic blocks.
    prev = load_previous_snapshot(date_str)
    snapshot = {
        "date": date_str,
        "week": f"{now.isocalendar().year}-W{now.isocalendar().week:02d}",
        "source": TRENDING_URL,
        "generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "items": top,
    }
    (DATA_DIR / f"{date_str}.json").write_text(
        json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    new_readme = HEADING_RE.sub(lambda m: m.group(1) + date_str + m.group(2), old_readme, count=1)
    new_readme = replace_block(
        new_readme, "TOP10",
        f"_数据抓取时间：{date_str}（UTC） · 来源：[GitHub Trending · Weekly]({TRENDING_URL})_\n\n{build_table(top)}",
    )
    new_readme = replace_block(new_readme, "HIGHLIGHTS", build_highlights(top, prev))
    README.write_text(new_readme, encoding="utf-8")

    # 4. Archive this week's README by date + rebuild archive index.
    week_archive = ARCHIVE_DIR / f"{date_str}.md"
    if not week_archive.exists() or week_archive.read_text(encoding="utf-8") != new_readme:
        week_archive.write_text(new_readme, encoding="utf-8")
    write_archive_index()

    print("top 10:")
    for i, it in enumerate(top, 1):
        print(f"  {i:2d}. {it['repo']} (+{it['stars_this_week']:,})")


if __name__ == "__main__":
    main()
