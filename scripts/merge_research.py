#!/usr/bin/env python3
"""
彙整 6 個研究面向的產物，輸出 Phase 1.5 研究品質檢查點的標準 Markdown 摘要表。
支援純網路搜尋、本地語料優先與純本地語料模式：
- 同時統計去重 URL 來源數與本地素材引用數
- 優先解析標準來源標籤（[一手] / [二手] / [本地] / [推測]），避免被內文一般詞彙干擾
- 優先擷取各檔案文末「## 矛盾與疑點」段落
- 額外盤點 references/sources/ 目錄下的本地一手素材數量

用法:
    python merge_research.py <目標Skill目錄路徑>

範例:
    python merge_research.py .agents/skills/charlie-munger-perspective
"""

import re
import sys
from pathlib import Path

AGENTS = {
    "01-writings": "1 著作、長文與系統授課",
    "02-conversations": "2 深度訪談、演講與 YouTube 對話",
    "03-expression-dna": "3 表達 DNA",
    "04-external-views": "4 他者視角與批評",
    "05-decisions": "5 決策紀錄與行動",
    "06-timeline": "6 時間線與近 12 個月動態",
}

URL_RE = re.compile(r"https?://[^\s\)\]>\"']+")
LOCAL_REF_RE = re.compile(r"(?:本地素材[:：]\s*([^\n\]）)]+)|\[本地\]|references/sources/[^\s\)\]]+)")


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def count_sources(content: str) -> dict:
    """統計網路 URL、本地素材引用與一手／二手標記數。"""
    urls = {u.rstrip(".,;:!?。，；") for u in URL_RE.findall(content)}
    local_matches = LOCAL_REF_RE.findall(content)
    local_lines = {
        line.strip()
        for line in content.splitlines()
        if LOCAL_REF_RE.search(line) and not URL_RE.search(line)
    }

    primary_tags = len(re.findall(r"\[一手\]|\[primary\]|可信度[:：]\s*一手", content, re.IGNORECASE))
    secondary_tags = len(re.findall(r"\[二手\]|\[secondary\]|可信度[:：]\s*二手", content, re.IGNORECASE))

    # 若檔案未使用結構化標籤，僅於含 URL 或「來源／出處」的行內做保守備援比對
    if primary_tags == 0 and secondary_tags == 0:
        for line in content.splitlines():
            if URL_RE.search(line) or "來源" in line or "出處" in line:
                if re.search(r"一手|primary|本人|原著|原文|逐字稿", line, re.IGNORECASE):
                    primary_tags += 1
                elif re.search(r"二手|secondary|轉述|傳記|書評", line, re.IGNORECASE):
                    secondary_tags += 1

    return {
        "unique_urls": len(urls),
        "local_refs": max(len(local_lines), 1 if local_matches and not local_lines else 0),
        "total_sources": len(urls) + len(local_lines),
        "primary": primary_tags,
        "secondary": secondary_tags,
    }


def extract_key_findings(content: str, max_items: int = 3) -> list[str]:
    """提取關鍵發現（排除「矛盾與疑點」與一般來源標題）。"""
    skip_titles = {"矛盾與疑點", "矛盾與張力", "來源列表", "參考來源", "研究來源", "調研來源"}
    headings = [
        h.strip()
        for h in re.findall(r"^##\s+(.+)$", content, re.MULTILINE)
        if h.strip() not in skip_titles
    ]
    if headings:
        return headings[:max_items]

    bolds = [b.strip() for b in re.findall(r"\*\*([^*]{2,40})\*\*", content)]
    if bolds:
        return bolds[:max_items]

    lines = [l.strip("-* ").strip() for l in content.splitlines() if l.strip() and not l.startswith("#")]
    return [l[:32] + "…" if len(l) > 32 else l for l in lines[:max_items]]


def extract_contradictions(files: dict[str, str]) -> list[str]:
    """優先擷取各報告文末「## 矛盾與疑點」條目，避免內文關鍵字誤報。"""
    contradictions: list[str] = []
    for key, content in files.items():
        label = AGENTS.get(key, key)
        sec = re.search(r"^##\s+矛盾與(?:疑點|張力)\s*\n(.*?)(?=^##\s|\Z)", content, re.MULTILINE | re.DOTALL)
        if sec:
            items = re.findall(r"^[-*]\s+(.+)$", sec.group(1), re.MULTILINE)
            for item in items:
                clean = item.strip()
                if clean and not re.search(r"^(?:無|暫無|無明顯矛盾)", clean):
                    contradictions.append(f"{label}：{clean[:80]}")
    return contradictions[:8]


def count_local_source_files(skill_dir: Path) -> int:
    sources_dir = skill_dir / "references" / "sources"
    if not sources_dir.exists():
        return 0
    return sum(1 for p in sources_dir.rglob("*") if p.is_file() and not p.name.startswith("."))


def count_holdout_cases(skill_dir: Path) -> int:
    holdout_file = skill_dir / "references" / "eval" / "holdout.md"
    if not holdout_file.exists():
        return 0
    text = holdout_file.read_text(encoding="utf-8-sig", errors="replace")
    return len(re.findall(r"^##\s+(?:題目|案例|Case)\s*\d*", text, re.MULTILINE | re.IGNORECASE))


def escape_md(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def main() -> None:
    configure_stdio()

    if len(sys.argv) < 2:
        print("用法: python merge_research.py <目標Skill目錄路徑>")
        sys.exit(1)

    skill_dir = Path(sys.argv[1])
    research_dir = skill_dir / "references" / "research"

    if not research_dir.exists():
        print(f"❌ 研究目錄不存在: {research_dir}")
        sys.exit(1)

    files: dict[str, str] = {}
    rows: list[str] = []
    total_urls = 0
    total_local_refs = 0
    total_primary = 0
    total_secondary = 0
    missing: list[str] = []
    thin: list[str] = []

    for key, label in AGENTS.items():
        md_file = research_dir / f"{key}.md"
        if not md_file.exists():
            missing.append(label)
            rows.append(f"| {label} | ❌ 缺失 | — | — |")
            continue

        content = md_file.read_text(encoding="utf-8-sig")
        files[key] = content
        stats = count_sources(content)
        findings = extract_key_findings(content)

        total_urls += stats["unique_urls"]
        total_local_refs += stats["local_refs"]
        total_primary += stats["primary"]
        total_secondary += stats["secondary"]

        if stats["total_sources"] == 0 and len(content.strip()) < 200:
            thin.append(label)

        src_desc = f"URL {stats['unique_urls']}"
        if stats["local_refs"] > 0:
            src_desc += f" + 本地 {stats['local_refs']}"

        tagged_total = stats["primary"] + stats["secondary"]
        ratio_str = f"{stats['primary']}/{tagged_total}" if tagged_total > 0 else "未標記"
        findings_str = escape_md("；".join(findings)) if findings else "—"
        if len(findings_str) > 60:
            findings_str = findings_str[:57] + "…"

        rows.append(f"| {label} | {src_desc} | {ratio_str} | {findings_str} |")

    contradictions = extract_contradictions(files)
    local_source_files = count_local_source_files(skill_dir)
    holdout_cases = count_holdout_cases(skill_dir)
    total_sources = total_urls + total_local_refs
    tagged_all = total_primary + total_secondary
    overall_ratio = (
        f"{total_primary}/{tagged_all} ({total_primary / tagged_all:.0%})"
        if tagged_all > 0
        else "未標記（請檢查 [一手]/[二手] 標籤）"
    )

    print("## Phase 1.5 研究品質摘要\n")
    print("| 研究面向 | 來源數量 | 一手／已標記 | 關鍵發現 |")
    print("|---|---|---|---|")
    for row in rows:
        print(row)

    print("\n### 總體指標")
    print(f"- **去重來源總數**：{total_sources}（網路 URL：{total_urls}；非 URL 本地引用：{total_local_refs}；`references/sources/` 歸檔數：{local_source_files}）")
    print(f"- **一手來源占比**：{overall_ratio}")
    print(f"- **Holdout 盲測題庫**：{holdout_cases} 題（`references/eval/holdout.md`）")
    print(f"- **缺失面向**：{', '.join(missing) if missing else '無'}")
    if thin:
        print(f"- **內容單薄面向**：{', '.join(thin)}")

    print("\n### 跨面向矛盾與疑點")
    if contradictions:
        for item in contradictions:
            print(f"- {item}")
    else:
        print("- 暫無明確標記之矛盾（請確認各報告是否如實填寫「## 矛盾與疑點」）")

    print("\n### 檢查點建議")
    warnings = []
    if total_sources < 10 and local_source_files == 0:
        warnings.append("總來源數 <10 且無本地歸檔素材，建議補充跨區／YouTube 研究或啟動冷門人物降級策略（2–3 個心智模型 + 擴大誠實邊界）。")
    if tagged_all > 0 and (total_primary / tagged_all) <= 0.5:
        warnings.append("一手來源占比 ≤50%，建議優先補充本人著作、原始長訪談或 YouTube 演講／授課逐字稿。")
    if missing:
        warnings.append(f"缺少面向：{', '.join(missing)}，請確認是否刻意省略或於誠實邊界註明。")
    if holdout_cases < 2:
        warnings.append("尚未於 references/eval/holdout.md 預留至少 2 題真實盲測案例（嚴禁寫入 SKILL.md），建議補齊以執行 Phase 4 A/B 增益測試。")

    if warnings:
        for w in warnings:
            print(f"- ⚠️ {w}")
    else:
        print("- ✅ 研究覆蓋與一手比例達標，經使用者確認後可進入 Phase 2 框架提煉。")


if __name__ == "__main__":
    main()
