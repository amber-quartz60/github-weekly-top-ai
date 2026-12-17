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
import time
import urllib.error
import urllib.parse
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

TRANSLATE_GLOSSARY = [
    ("事后诸葛亮：", "Hindsight："),
    ("克劳德", "Claude"),
    ("氛围编码", "Vibe Coding"),
    ("氛围编程", "Vibe Coding"),
    ("人工智能代理", "AI 智能体"),
    ("AI 代理", "AI 智能体"),
    ("编码代理", "编码智能体"),
    ("代理工程", "智能体工程"),
    ("智能代理", "智能体"),
    ("代理商", "智能体"),
    ("代理", "智能体"),
]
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
    return any(re.search(p, haystack) for p in AI_KEYWORDS)


def _get_json(url: str, timeout: int = 15) -> object:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _translate_gtx(chunk: str) -> str:
    params = urllib.parse.urlencode({
        "client": "gtx", "sl": "en", "tl": "zh-CN", "dt": "t", "q": chunk,
    })
    data = _get_json(f"https://translate.googleapis.com/translate_a/single?{params}")
    segments = data[0] or []
    return "".join(seg[0] for seg in segments if seg and seg[0]).strip()


def _translate_clients5(chunk: str) -> str:
    params = urllib.parse.urlencode({
        "client": "dict-chrome-ex", "sl": "en", "tl": "zh-CN", "dt": "t", "q": chunk,
    })
    data = _get_json(f"https://clients5.google.com/translate_a/t?{params}")
    if not data:
        raise ValueError("empty translation response")
    first = data[0] if isinstance(data, list) else data
    if isinstance(first, list):
        if first and isinstance(first[0], list):
            return "".join(seg[0] for seg in first if seg and seg[0]).strip()
        return str(first[0]).strip()
    return str(first).strip()


def _translate_mymemory(chunk: str) -> str:
    parts: list[str] = []
    rest = chunk
    while rest:
        piece = rest[:450]
        if len(rest) > 450:
            cut = max(piece.rfind(". "), piece.rfind(" "))
            if cut > 100:
                piece = rest[:cut + 1]
        params = urllib.parse.urlencode({"q": piece, "langpair": "en|zh-CN"})
        data = _get_json(f"https://api.mymemory.translated.net/get?{params}")
        translated = (data.get("responseData") or {}).get("translatedText", "")
        if not translated or "MYMEMORY WARNING" in translated.upper():
            raise ValueError("MyMemory limit or empty response")
        parts.append(translated.strip())
        rest = rest[len(piece):].lstrip()
    return " ".join(parts).strip()


TRANSLATORS = [
    ("google-gtx", _translate_gtx),
    ("google-clients5", _translate_clients5),
    ("mymemory", _translate_mymemory),
]


def _cjk_ratio(text: str) -> float:
    visible = [c for c in text if not c.isspace()]
    if not visible:
        return 0.0
    return sum(1 for c in visible if "\u4e00" <= c <= "\u9fff") / len(visible)


def _split_chunks(text: str, limit: int = 1500) -> list[str]:
    chunks, rest = [], text.strip()
    while len(rest) > limit:
        cut = max(rest.rfind("。", 0, limit), rest.rfind(". ", 0, limit), rest.rfind("\n", 0, limit))
        cut = cut + 1 if cut > 200 else limit
        chunks.append(rest[:cut].strip())
        rest = rest[cut:].strip()
    if rest:
        chunks.append(rest)
    return chunks


def translate_to_zh(text: str, state: dict) -> str:
    """Translate text to Simplified Chinese using public translation endpoints.

    Tries providers in order, remembers the first working provider for subsequent
    calls, applies a small terminology glossary, and falls back to the original.
    """
    if not text.strip():
        return ""
    if _cjk_ratio(text) > 0.35:
        return text.strip()

    chunks = _split_chunks(text)
    translated: list[str] = []
    for chunk in chunks:
        result, ok = chunk, False
        start = state.get("provider", 0)
        for offset in range(len(TRANSLATORS)):
            idx = (start + offset) % len(TRANSLATORS)
            name, fn = TRANSLATORS[idx]
            try:
                result = fn(chunk)
                if result:
                    state["provider"] = idx
                    ok = True
                    break
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError,
                    ValueError, IndexError, KeyError, TypeError):
                print(f"warning: translator {name} failed for chunk", file=sys.stderr)
        if not ok:
            print("warning: all translators failed, keeping original text", file=sys.stderr)
        translated.append(result)
        time.sleep(0.3)

    out = " ".join(part for part in translated if part).strip() or text
    for src, dst in TRANSLATE_GLOSSARY:
        out = out.replace(src, dst)
    # Add spaces between Chinese characters and adjacent Latin letters/numbers.
    out = re.sub(r"(?<=[\u4e00-\u9fff])(?=[A-Za-z0-9])", " ", out)
    out = re.sub(r"(?<=[A-Za-z0-9])(?=[\u4e00-\u9fff])", " ", out)
    return re.sub(r"\s{2,}", " ", out).strip()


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
        "| # | 项目 | 本周新增 ⭐ | 总 Stars | 语言 | 简介（中文） |",
        "| :-: | --- | ---: | ---: | --- | --- |",
    ]
    for i, it in enumerate(top, 1):
        desc = (it.get("description_zh") or it["description"]).replace("|", "\\|") or "—"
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

    leader_desc = leader.get("description_zh") or leader["description"] or "—"
    lines = [
        f"- **榜首**：[**{leader['repo']}**]({leader['url']}) 本周新增 +{leader['stars_this_week']:,} Stars — {leader_desc}",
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

    # Translate descriptions of the selected top 10 into Chinese.
    translator_state: dict = {"provider": 0}
    for it in top:
        it["description_zh"] = translate_to_zh(it["description"], translator_state)
        print(f"translated: {it['repo']} -> {it['description_zh'][:60]}")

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
