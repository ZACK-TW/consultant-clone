#!/usr/bin/env python3
"""
Phase 4 靜態品質自檢腳本：逐項驗證生成的 SKILL.md 是否符合顧問分身品質標準。
支援人物 Skill（--mode person，預設）與主題 Skill（--mode topic），並支援冷門語料模式（--low-source）。

用法:
    python quality_check.py <SKILL.md路徑> [--mode person|topic] [--low-source]

範例:
    python quality_check.py .agents/skills/charlie-munger-perspective/SKILL.md
    python quality_check.py .agents/skills/product-restraint-framework/SKILL.md --mode topic
"""

import argparse
import re
import sys
from pathlib import Path


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def extract_section(content: str, heading_pattern: str) -> str:
    """擷取符合 heading_pattern 的二級標題（##）區塊內容。"""
    match = re.search(
        rf"^##\s+[^\n]*(?:{heading_pattern})[^\n]*\n(.*?)(?=^##\s|\Z)",
        content,
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )
    return match.group(1) if match else ""


def check_frontmatter(content: str) -> tuple[bool, str]:
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
    if not match:
        return False, "❌ 缺少 YAML Frontmatter"
    fm = match.group(1)
    has_name = bool(re.search(r"^name:\s*[a-z0-9][a-z0-9-]*\s*$", fm, re.MULTILINE))
    has_desc = bool(re.search(r"^description:\s*\S+", fm, re.MULTILINE))
    if has_name and has_desc:
        return True, "name 與 description 完整 ✅"
    missing = []
    if not has_name:
        missing.append("name（需為小寫英數與連字號）")
    if not has_desc:
        missing.append("description")
    return False, f"❌ Frontmatter 不完整：缺少 {', '.join(missing)}"


def check_placeholders(content: str) -> tuple[bool, str]:
    """檢查是否殘留未替換的模板佔位符。"""
    # 忽略程式碼區塊內示範
    cleaned = re.sub(r"```.*?```", "", content, flags=re.DOTALL)
    suspicious = re.findall(
        r"\[(?:人名|主題名稱|person-slug|topic-slug|來源\d+|來源總數|模型名稱|規則名稱|YYYY-MM-DD|具體局限\d+|一句[^\]]*|English[^\]]*)\]",
        cleaned,
    )
    if suspicious:
        uniq = sorted(set(suspicious))[:5]
        return False, f"❌ 殘留未替換佔位符：{', '.join(uniq)}"
    return True, "無未替換佔位符 ✅"


def parse_mental_models(content: str) -> list[tuple[str, str]]:
    section = extract_section(content, r"心智模型|Mental Models?")
    if not section:
        return []
    parts = re.split(r"(?=^###\s+)", section, flags=re.MULTILINE)
    models: list[tuple[str, str]] = []
    for part in parts:
        m = re.match(r"^###\s+(.+?)\n(.*)", part, re.DOTALL)
        if m:
            models.append((m.group(1).strip(), m.group(2)))
    return models


def check_mental_models_and_limitations(content: str, low_source: bool) -> tuple[bool, str]:
    models = parse_mental_models(content)
    count = len(models)
    min_m, max_m = (2, 3) if low_source else (3, 7)
    if not (min_m <= count <= max_m):
        return False, f"❌ 偵測到 {count} 個心智模型（應為 {min_m}–{max_m} 個）"

    missing_lim = [
        title for title, body in models
        if not re.search(r"局限|失效|不適用|盲區|誤用|limitation|blind spot", body, re.IGNORECASE)
    ]
    if missing_lim:
        return False, f"❌ {count} 個模型中，以下缺少明確局限性：{', '.join(missing_lim[:3])}"
    return True, f"{count} 個心智模型，且逐項皆含失效局限 ✅"


def check_heuristics(content: str) -> tuple[bool, str]:
    section = extract_section(content, r"決策啟發式|Heuristics?")
    if not section:
        return False, "❌ 未找到「決策啟發式」段落"
    items = re.findall(r"^\d+\.\s+\S+", section, re.MULTILINE)
    if not items:
        items = re.findall(r"^[-*]\s+\*\*[^*]+\*\*", section, re.MULTILINE)
    count = len(items)
    passed = 5 <= count <= 10
    return passed, f"決策啟發式 {count} 條 {'✅' if passed else '❌（應為 5–10 條）'}"


def check_agentic_protocol(content: str) -> tuple[bool, str]:
    section = extract_section(content, r"回答工作流|Agentic Protocol")
    if not section:
        return False, "❌ 缺少「回答工作流（Agentic Protocol）」段落"
    has_step1 = bool(re.search(r"Step\s*1", section, re.IGNORECASE))
    has_step2 = bool(re.search(r"Step\s*2", section, re.IGNORECASE))
    has_step3 = bool(re.search(r"Step\s*3", section, re.IGNORECASE))
    if has_step1 and has_step2 and has_step3:
        return True, "具備完整 Step 1–3 查證與輸出流程 ✅"
    return False, "❌ Agentic Protocol 缺少完整的 Step 1 / Step 2 / Step 3"


def check_voice_or_schools(content: str, mode: str) -> tuple[bool, str]:
    if mode == "topic":
        section = extract_section(content, r"框架概覽|流派地圖|School")
        if not section:
            return False, "❌ 主題 Skill 缺少「框架概覽與流派地圖」段落"
        rows = [l for l in section.splitlines() if l.strip().startswith("|") and "---" not in l]
        passed = len(rows) >= 3  # 標題列 + 至少 2 個流派
        return passed, f"流派對照表（{max(0, len(rows) - 1)} 個流派） {'✅' if passed else '❌（建議至少 2 個流派）'}"

    section = extract_section(content, r"表達\s*DNA|Expression\s*DNA|表達風格")
    if not section:
        return False, "❌ 未找到「表達 DNA」段落"
    markers = set(re.findall(r"句式|詞彙|語氣|幽默|節奏|確定性|引用|口頭禪|禁忌詞", section))
    passed = len(markers) >= 4
    return passed, f"表達 DNA 涵蓋 {len(markers)} 項特徵（{', '.join(sorted(markers))}） {'✅' if passed else '❌（應 ≥4 項）'}"


def check_honest_boundary(content: str) -> tuple[bool, str]:
    section = extract_section(content, r"誠實邊界|Honest Boundary")
    if not section:
        return False, "❌ 未找到「誠實邊界」段落"
    items = re.findall(r"^[-*]\s+\S+", section, re.MULTILINE)
    has_date = bool(re.search(r"20\d{2}[-/年]\d{1,2}", section))
    count = len(items)
    if count >= 3 and has_date:
        return True, f"誠實邊界 {count} 條且已標註研究日期 ✅"
    reasons = []
    if count < 3:
        reasons.append(f"僅 {count} 條（應 ≥3 條）")
    if not has_date:
        reasons.append("缺少具體研究日期")
    return False, f"❌ 誠實邊界不足：{'、'.join(reasons)}"


def check_tensions(content: str, mode: str) -> tuple[bool, str]:
    if mode == "topic":
        section = extract_section(content, r"流派分歧|核心張力|張力|Tension")
    else:
        section = extract_section(content, r"價值觀與反模式|內在張力|矛盾與張力")
    if not section:
        return False, "❌ 未找到張力／矛盾段落"

    # 若人物 Skill 中「內在張力」在子標或加粗小節下，優先擷取該子段
    sub = re.search(
        r"(?:內在張力|我自己也沒想清楚的|核心張力|流派分歧).*?\n(.*)",
        section,
        re.DOTALL,
    )
    target = sub.group(1) if sub else section
    bullet_items = re.findall(r"^\s*[-*]\s+\S+", target, re.MULTILINE)
    count = len(bullet_items)
    passed = count >= 2
    return passed, f"內在張力／分歧 {count} 對 {'✅' if passed else '❌（應 ≥2 對）'}"


def check_primary_sources(content: str) -> tuple[bool, str]:
    section = extract_section(content, r"研究來源|調研來源|附錄|Sources?|References?")
    if not section:
        return False, "❌ 未找到「研究來源」段落"

    primary_match = re.search(
        r"^###\s+[^\n]*(?:一手來源|Primary)[^\n]*\n(.*?)(?=^###\s|\Z)",
        section,
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )
    secondary_match = re.search(
        r"^###\s+[^\n]*(?:二手來源|Secondary)[^\n]*\n(.*?)(?=^###\s|\Z)",
        section,
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )

    if primary_match or secondary_match:
        p_count = len(re.findall(r"^[-*]\s+\S+", primary_match.group(1), re.MULTILINE)) if primary_match else 0
        s_count = len(re.findall(r"^[-*]\s+\S+", secondary_match.group(1), re.MULTILINE)) if secondary_match else 0
    else:
        p_count = len(re.findall(r"\[一手\]|\[primary\]", section, re.IGNORECASE))
        s_count = len(re.findall(r"\[二手\]|\[secondary\]", section, re.IGNORECASE))

    total = p_count + s_count
    if total == 0:
        return False, "❌ 研究來源未區分「### 一手來源」與「### 二手來源」條目"

    ratio = p_count / total
    passed = ratio > 0.5
    return passed, f"一手來源條目 {p_count}/{total} ({ratio:.0%}) {'✅' if passed else '❌（應 >50%）'}"


def main() -> None:
    configure_stdio()

    parser = argparse.ArgumentParser(description="檢查生成的顧問分身 SKILL.md 品質")
    parser.add_argument("skill_md", help="目標 SKILL.md 路徑")
    parser.add_argument("--mode", choices=["person", "topic"], default="person", help="檢核模式（預設 person）")
    parser.add_argument("--low-source", action="store_true", help="冷門語料模式（心智模型下限降為 2–3 個）")
    args = parser.parse_args()

    skill_path = Path(args.skill_md)
    if not skill_path.exists():
        print(f"❌ 檔案不存在: {skill_path}")
        sys.exit(1)

    content = skill_path.read_text(encoding="utf-8-sig")

    checks = [
        ("Frontmatter 格式", lambda c: check_frontmatter(c)),
        ("佔位符清理", lambda c: check_placeholders(c)),
        ("心智模型與局限", lambda c: check_mental_models_and_limitations(c, args.low_source)),
        ("決策啟發式", lambda c: check_heuristics(c)),
        ("回答工作流", lambda c: check_agentic_protocol(c)),
        ("流派地圖" if args.mode == "topic" else "表達 DNA", lambda c: check_voice_or_schools(c, args.mode)),
        ("誠實邊界與日期", lambda c: check_honest_boundary(c)),
        ("張力／流派分歧", lambda c: check_tensions(c, args.mode)),
        ("一手來源占比", lambda c: check_primary_sources(c)),
    ]

    print(f"品質檢查 [{args.mode}]: {skill_path}")
    print("=" * 60)

    passed_count = 0
    for name, fn in checks:
        passed, detail = fn(content)
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {name:<14} {status}  {detail}")
        if passed:
            passed_count += 1

    total = len(checks)
    print("=" * 60)
    print(f"結果：{passed_count}/{total} 通過")

    if passed_count == total:
        print("🎉 全部通過，可進入獨立子 Agent 實戰測試與交付")
    elif passed_count >= total - 1:
        print("⚠️ 尚有 1 項未通過，建議修復後交付")
    else:
        print("❌ 多項未通過，請回到 Phase 2／Phase 3 修正")

    sys.exit(0 if passed_count == total else 1)


if __name__ == "__main__":
    main()
