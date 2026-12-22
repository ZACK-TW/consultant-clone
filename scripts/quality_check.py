#!/usr/bin/env python3
"""
Phase 4 靜態品質與跨檔案溯源自檢腳本（v2.0，共 11 項檢核）。
自動相容：
- v2.0 雙層架構（熱區 SKILL.md + 冷區 references/dossier.md）
- v1 單檔架構（僅 SKILL.md）
支援人物 Skill（--mode person，預設）、主題 Skill（--mode topic）與冷門語料模式（--low-source）。

用法:
    python quality_check.py <SKILL.md路徑> [--mode person|topic] [--low-source]
"""

import argparse
import re
import sys
from pathlib import Path

URL_RE = re.compile(r"https?://[^\s\)\]>\"']+")


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def extract_section(content: str, heading_pattern: str) -> str:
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


def check_placeholders(content: str, dossier_content: str) -> tuple[bool, str]:
    combined = content + "\n" + dossier_content
    cleaned = re.sub(r"```.*?```", "", combined, flags=re.DOTALL)
    suspicious = re.findall(
        r"\[(?:人名|主題名稱|person-slug|topic-slug|來源\d+|來源總數|模型名稱|規則名稱|YYYY-MM-DD|具體局限\d+|一句[^\]]*|English[^\]]*|張力\s*\d+[^\]]*)\]",
        cleaned,
    )
    if suspicious:
        uniq = sorted(set(suspicious))[:5]
        return False, f"❌ 殘留未替換佔位符：{', '.join(uniq)}"
    return True, "無未替換佔位符 ✅"


def check_hot_tier_length(content: str, has_dossier: bool) -> tuple[bool, str]:
    lines = len(content.splitlines())
    if has_dossier:
        if lines <= 250:
            return True, f"雙層架構熱區 {lines} 行（≤250 行） ✅"
        return False, f"❌ 雙層架構熱區達 {lines} 行（建議 ≤200 行，上限 250 行；請將詳細證據移至 references/dossier.md）"
    return True, f"單檔架構 {lines} 行（建議升級為雙層熱區＋dossier.md） ✅"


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
    has_s1 = bool(re.search(r"Step\s*1\b", section, re.IGNORECASE))
    has_s15 = bool(re.search(r"Step\s*1\.5|前提審計|Premise Audit", section, re.IGNORECASE))
    has_s2 = bool(re.search(r"Step\s*2\b", section, re.IGNORECASE))
    has_s3 = bool(re.search(r"Step\s*3\b", section, re.IGNORECASE))
    if has_s1 and has_s15 and has_s2 and has_s3:
        return True, "具備完整 Step 1 / Step 1.5 前提審計 / Step 2 / Step 3 ✅"
    missing = []
    if not has_s1:
        missing.append("Step 1")
    if not has_s15:
        missing.append("Step 1.5（前提審計）")
    if not has_s2:
        missing.append("Step 2")
    if not has_s3:
        missing.append("Step 3")
    return False, f"❌ Agentic Protocol 缺少：{', '.join(missing)}"


def check_anti_sycophancy(content: str, mode: str) -> tuple[bool, str]:
    if mode == "topic":
        section = extract_section(content, r"顧問運作")
        has_rule = bool(re.search(r"反討好|和稀泥|直言|盲區", section))
        if section and has_rule:
            return True, "具備顧問中立權衡與反討好規範 ✅"
        return False, "❌ 缺少「顧問運作與反討好規則」段落"

    section = extract_section(content, r"角色扮演")
    if not section:
        return False, "❌ 缺少「角色扮演與反討好規則」段落"
    has_level = bool(re.search(r"[1-5]\s*/\s*5|直率|挑剔強度", section))
    has_anti = bool(re.search(r"反討好|附和|錯誤假設|前提", section))
    if has_level and has_anti:
        return True, "具備直率強度分級與反討好底線 ✅"
    return False, "❌ 角色規則缺少「直率強度（1–5 級）」或「反討好底線」規範"


def check_voice_or_schools(content: str, mode: str) -> tuple[bool, str]:
    if mode == "topic":
        section = extract_section(content, r"框架概覽|流派地圖|School")
        if not section:
            return False, "❌ 主題 Skill 缺少「框架概覽與流派地圖」段落"
        rows = [l for l in section.splitlines() if l.strip().startswith("|") and "---" not in l]
        passed = len(rows) >= 3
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
        section = extract_section(content, r"價值觀|內在張力|矛盾與張力")
    if not section:
        return False, "❌ 未找到張力／矛盾段落"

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


def normalize_url(url: str) -> str:
    return url.rstrip(".,;:!?。，；）】]").lower()


def check_sources_and_traceability(
    content: str,
    dossier_content: str,
    skill_dir: Path,
) -> tuple[bool, str]:
    # 優先於冷區 dossier.md 尋找來源附錄，找不到則回熱區 SKILL.md 尋找（相容單檔）
    source_holder = dossier_content if dossier_content else content
    section = extract_section(source_holder, r"研究來源|調研來源|附錄|Sources?|References?")
    if not section and dossier_content:
        section = extract_section(content, r"研究來源|調研來源|附錄|Sources?|References?")
    if not section:
        return False, "❌ 未找到「研究來源」段落（請確認 SKILL.md 或 references/dossier.md）"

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
    if ratio <= 0.5:
        return False, f"❌ 一手來源條目 {p_count}/{total} ({ratio:.0%})，未達 >50%"

    # 跨檔案溯源核驗：比對附錄中出現的 URL 是否都曾出現在 references/research/*.md
    research_dir = skill_dir / "references" / "research"
    if research_dir.exists():
        research_urls: set[str] = set()
        for rfile in research_dir.glob("*.md"):
            rtext = rfile.read_text(encoding="utf-8-sig", errors="replace")
            research_urls.update(normalize_url(u) for u in URL_RE.findall(rtext))

        cited_urls = {normalize_url(u) for u in URL_RE.findall(section)}
        if cited_urls and research_urls:
            orphans = sorted(cited_urls - research_urls)
            if orphans:
                return (
                    False,
                    f"❌ 發現 {len(orphans)} 筆未出現在 references/research/ 的孤兒 URL（防幻覺引用）：{orphans[0]}",
                )
            return True, f"一手占比 {p_count}/{total} ({ratio:.0%})，且 {len(cited_urls)} 筆 URL 全數溯源一致 ✅"

    return True, f"一手來源條目 {p_count}/{total} ({ratio:.0%}) ✅"


def main() -> None:
    configure_stdio()

    parser = argparse.ArgumentParser(description="檢查生成的顧問分身 SKILL.md 品質與跨檔案溯源")
    parser.add_argument("skill_md", help="目標 SKILL.md 路徑")
    parser.add_argument("--mode", choices=["person", "topic"], default="person", help="檢核模式（預設 person）")
    parser.add_argument("--low-source", action="store_true", help="冷門語料模式（心智模型下限降為 2–3 個）")
    args = parser.parse_args()

    skill_path = Path(args.skill_md).resolve()
    if not skill_path.exists():
        print(f"❌ 檔案不存在: {skill_path}")
        sys.exit(1)

    skill_dir = skill_path.parent
    dossier_path = skill_dir / "references" / "dossier.md"
    has_dossier = dossier_path.exists()

    content = skill_path.read_text(encoding="utf-8-sig")
    dossier_content = dossier_path.read_text(encoding="utf-8-sig") if has_dossier else ""

    checks = [
        ("Frontmatter 格式", lambda: check_frontmatter(content)),
        ("佔位符清理", lambda: check_placeholders(content, dossier_content)),
        ("雙層熱區行數", lambda: check_hot_tier_length(content, has_dossier)),
        ("心智模型與局限", lambda: check_mental_models_and_limitations(content, args.low_source)),
        ("決策啟發式", lambda: check_heuristics(content)),
        ("回答工作流", lambda: check_agentic_protocol(content)),
        ("反討好與規則", lambda: check_anti_sycophancy(content, args.mode)),
        ("流派地圖" if args.mode == "topic" else "表達 DNA", lambda: check_voice_or_schools(content, args.mode)),
        ("誠實邊界與日期", lambda: check_honest_boundary(content)),
        ("張力／流派分歧", lambda: check_tensions(content, args.mode)),
        ("一手占比與溯源", lambda: check_sources_and_traceability(content, dossier_content, skill_dir)),
    ]

    arch_tag = "雙層" if has_dossier else "單檔"
    print(f"品質檢查 [{args.mode} | {arch_tag}]: {skill_path}")
    print("=" * 64)

    passed_count = 0
    for name, fn in checks:
        passed, detail = fn()
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {name:<14} {status}  {detail}")
        if passed:
            passed_count += 1

    total = len(checks)
    print("=" * 64)
    print(f"結果：{passed_count}/{total} 通過")

    if passed_count == total:
        print("🎉 全部通過，可進入 Phase 4 獨立 Holdout 盲測與對抗壓力測試")
    elif passed_count >= total - 1:
        print("⚠️ 尚有 1 項未通過，建議修復後交付")
    else:
        print("❌ 多項未通過，請回到 Phase 2／Phase 3 修正")

    sys.exit(0 if passed_count == total else 1)


if __name__ == "__main__":
    main()
