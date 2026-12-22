#!/usr/bin/env python3
"""
跨平台顧問分身盤點腳本（支援 Antigravity / Codex / Claude Code）。
自動掃描專案與全域技能目錄下的 *-perspective（人物分身）與 *-framework（主題框架），
列出模型數、熱區行數、架構版本（雙層／單檔）、研究日期與過期提醒（預設超過 180 天建議增量更新）。

用法:
    python list_clones.py [--dir 自訂掃描路徑 ...] [--stale-days 180] [--json]
"""

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def default_skill_roots(cwd: Path) -> list[tuple[str, Path]]:
    home = Path.home()
    repo_presets = Path(__file__).resolve().parent.parent / "presets-clones"
    return [
        ("內建預設顧問分身", repo_presets),
        ("專案（Antigravity / Codex）", cwd / ".agents" / "skills"),
        ("專案（Claude Code）", cwd / ".claude" / "skills"),
        ("專案（本機 skills）", cwd / "skills"),
        ("全域（Antigravity）", home / ".gemini" / "config" / "skills"),
        ("全域（Codex）", home / ".codex" / "skills"),
        ("全域（Claude Code）", home / ".claude" / "skills"),
    ]


def parse_research_date(text: str) -> dt.date | None:
    m = re.search(r"(?:研究時間|調研時間)[^\n\d]*(20\d{2})[-/年](\d{1,2})(?:[-/月](\d{1,2}))?", text)
    if not m:
        return None
    year, month = int(m.group(1)), int(m.group(2))
    day = int(m.group(3)) if m.group(3) else 1
    try:
        return dt.date(year, month, day)
    except ValueError:
        return None


def inspect_clone(skill_dir: Path, source_label: str, stale_days: int) -> dict | None:
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return None

    content = skill_md.read_text(encoding="utf-8-sig", errors="replace")
    lines = len(content.splitlines())

    name_m = re.search(r"^name:\s*([a-z0-9][a-z0-9-]*)\s*$", content, re.MULTILINE)
    name = name_m.group(1) if name_m else skill_dir.name

    if skill_dir.name.endswith("-perspective") or name.endswith("-perspective"):
        kind = "人物分身"
    elif skill_dir.name.endswith("-framework") or name.endswith("-framework"):
        kind = "主題框架"
    else:
        return None

    # 計算心智模型數
    mm_sec = re.search(
        r"^##\s+[^\n]*(?:心智模型|Mental Models?)[^\n]*\n(.*?)(?=^##\s|\Z)",
        content,
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )
    models_count = len(re.findall(r"^###\s+", mm_sec.group(1), re.MULTILINE)) if mm_sec else 0

    dossier = skill_dir / "references" / "dossier.md"
    arch = "雙層（熱+冷）" if dossier.exists() else "單檔"

    r_date = parse_research_date(content)
    if r_date is None and dossier.exists():
        r_date = parse_research_date(dossier.read_text(encoding="utf-8-sig", errors="replace"))

    today = dt.date.today()
    days_ago = (today - r_date).days if r_date else None
    is_stale = days_ago is not None and days_ago > stale_days

    return {
        "name": name,
        "kind": kind,
        "location": source_label,
        "path": str(skill_dir),
        "arch": arch,
        "hot_lines": lines,
        "models": models_count,
        "research_date": r_date.isoformat() if r_date else "未標註",
        "days_ago": days_ago,
        "stale": is_stale,
    }


def main() -> None:
    configure_stdio()

    parser = argparse.ArgumentParser(description="跨平台盤點現有顧問分身與過期狀態")
    parser.add_argument("--dir", action="append", default=[], help="額外指定要掃描的技能目錄（可重複指定）")
    parser.add_argument("--stale-days", type=int, default=180, help="超過幾天標註建議增量更新（預設 180）")
    parser.add_argument("--json", action="store_true", help="以 JSON 格式輸出")
    args = parser.parse_args()

    roots: list[tuple[str, Path]] = []
    for d in args.dir:
        roots.append(("指定目錄", Path(d)))
    roots.extend(default_skill_roots(Path.cwd()))

    seen_dirs: set[Path] = set()
    clones: list[dict] = []

    for label, root in roots:
        if not root.exists() or not root.is_dir():
            continue
        for child in sorted(root.iterdir()):
            if not child.is_dir():
                continue
            resolved = child.resolve()
            if resolved in seen_dirs:
                continue
            info = inspect_clone(child, label, args.stale_days)
            if info:
                seen_dirs.add(resolved)
                clones.append(info)

    if args.json:
        print(json.dumps({"count": len(clones), "clones": clones}, ensure_ascii=False, indent=2))
        sys.exit(0)

    if not clones:
        print("目前於 Antigravity / Codex / Claude Code 技能目錄中尚未偵測到任何既有顧問分身（*-perspective 或 *-framework）。")
        sys.exit(0)

    print(f"## 既有顧問分身總覽（共 {len(clones)} 個）\n")
    print("| 名稱 | 類型 | 架構 | 熱區行數 | 模型數 | 研究日期 | 狀態 | 來源位置 |")
    print("|---|---|---|---:|---:|---|---|---|")
    for c in clones:
        if c["stale"]:
            status = f"⚠️ 距今 {c['days_ago']} 天（建議增量更新）"
        elif c["days_ago"] is not None:
            status = f"✅ 距今 {c['days_ago']} 天"
        else:
            status = "ℹ️ 未標註日期"
        print(
            f"| `{c['name']}` | {c['kind']} | {c['arch']} | {c['hot_lines']} | "
            f"{c['models']} | {c['research_date']} | {status} | {c['location']} |"
        )


if __name__ == "__main__":
    main()
