#!/usr/bin/env python3
"""Fetch GitHub Trending (weekly), filter AI-related repositories, keep Top 10.

Updates the table between TOP10 markers in README.md and writes a JSON snapshot
to data/YYYY-MM-DD.json. Uses only the Python standard library.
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
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
DATA_DIR = ROOT / "data"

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


def update_readme(table: str, date_str: str) -> None:
    text = README.read_text(encoding="utf-8")
    start, end = "<!-- TOP10:START -->", "<!-- TOP10:END -->"
    if start not in text or end not in text:
        raise SystemExit("README.md is missing TOP10 markers")
    block = f"{start}\n_数据抓取时间：{date_str}（UTC） · 来源：[GitHub Trending · Weekly]({TRENDING_URL})_\n\n{table}\n{end}"
    new_text = re.sub(re.escape(start) + r".*?" + re.escape(end), lambda _: block, text, count=1, flags=re.S)
    README.write_text(new_text, encoding="utf-8")


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN")
    now = dt.datetime.now(dt.timezone.utc)
    date_str = now.strftime("%Y-%m-%d")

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

    DATA_DIR.mkdir(exist_ok=True)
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
    update_readme(build_table(top), date_str)
    print("top 10:")
    for i, it in enumerate(top, 1):
        print(f"  {i:2d}. {it['repo']} (+{it['stars_this_week']:,})")


if __name__ == "__main__":
    main()
