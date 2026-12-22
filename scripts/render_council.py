#!/usr/bin/env python3
"""
經典 MMORPG（RO／天堂質感）圓桌會議視覺化渲染腳本（支援 Windows / macOS / Linux）。
將結構化圓桌 JSON 注入實景公會大廳模板，輸出單一可離線開啟的 16:9 互動遊戲風格 HTML：
- 自動內嵌 assets/guild-hall-bg.webp 公會大廳實景底圖（亦支援自訂 background_path）
- 人物半身立繪採三層銜接：
  1. 優先內嵌自訂手繪半身立繪（portrait_path，轉 Base64 離線不破圖）
  2. 未指定圖檔時，自動套用內建 3 款 RO／天堂風手繪去背半身立繪（strategist / patriarch / negotiator）
  3. 若內建圖檔缺失，才退回原創手繪 SVG 半身立繪
- 支援 --append 讀取既有圓桌 HTML，將新回合對話增量追加進同一間議會廳

用法:
    python render_council.py <council.json> [output.html] [--append existing.html]
"""

import argparse
import base64
import html
import json
import mimetypes
import re
import sys
from pathlib import Path

DEFAULT_PALETTE = [
    "#d4a459",  # 暖黃銅金
    "#5d84ab",  # 普隆德拉天藍
    "#c97a63",  # 紅木赤陶
]

PRESET_ALIASES = {
    "strategist": "m01_strategist",
    "patriarch": "m02_patriarch",
    "negotiator": "m03_negotiator",
    "scientist": "m04_scientist",
    "founder": "m05_founder",
    "philosopher": "m06_philosopher",
    "artisan": "m07_artisan",
    "investor": "m08_investor",
    "creator": "m09_creator",
    "judge": "m10_judge",
    "commander": "f01_commander",
    "matriarch": "f02_matriarch",
    "diplomat": "f03_diplomat",
    "f_scientist": "f04_scientist",
    "f_founder": "f05_founder",
    "f_strategist": "f06_strategist",
    "designer": "f07_designer",
    "mentor": "f08_mentor",
    "f_creator": "f09_creator",
    "analyst": "f10_analyst",
}


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def encode_image_file(img_path: Path) -> str | None:
    if not img_path.exists() or not img_path.is_file():
        return None
    mime, _ = mimetypes.guess_type(str(img_path))
    if not mime:
        ext = img_path.suffix.lower()
        mime = {
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".webp": "image/webp",
            ".svg": "image/svg+xml",
        }.get(ext, "image/png")
    raw = img_path.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{b64}"


def build_handdrawn_halfbody_svg(advisor: dict, idx: int) -> str:
    """僅當自訂立繪與內建手繪預設圖皆不存在時的最終備援 SVG 立繪。"""
    accent = advisor.get("color") or DEFAULT_PALETTE[idx % len(DEFAULT_PALETTE)]
    uid = f"sk{idx}_{abs(hash(advisor.get('id', str(idx)))) % 9999}"
    return (
        f'<svg viewBox="0 0 180 240" xmlns="http://www.w3.org/2000/svg" aria-label="{html.escape(advisor.get("name", "顧問"))}">'
        '<defs>'
        f'<filter id="ink_{uid}" x="-5%" y="-5%" width="110%" height="110%">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="2" result="noise"/>'
        '<feDisplacementMap in="SourceGraphic" in2="noise" scale="1.2" xChannelSelector="R" yChannelSelector="G"/>'
        '</filter>'
        '</defs>'
        f'<g filter="url(#ink_{uid})">'
        f'<path d="M22 240 C26 172, 52 148, 78 140 L90 174 L102 140 C128 148, 154 172, 158 240 Z" fill="#231912" stroke="{accent}" stroke-width="2.2"/>'
        '<path d="M79 116 L79 144 C85 149, 95 149, 101 144 L101 116 Z" fill="#cfb99e" stroke="#3b2c20" stroke-width="1.3"/>'
        '<path d="M62 72 C62 46, 74 36, 90 36 C106 36, 118 46, 118 72 C118 98, 106 122, 90 124 C74 122, 62 98, 62 72 Z" fill="#dcc7ab" stroke="#3b2c20" stroke-width="1.8"/>'
        '<path d="M58 68 C58 40, 72 28, 90 28 C110 28, 122 42, 120 70 C112 56, 102 50, 90 50 C78 50, 66 56, 58 68 Z" fill="#2c2119" stroke="#e9dcc7" stroke-width="1.4"/>'
        '<circle cx="78" cy="78" r="2.2" fill="#2c2119"/><circle cx="102" cy="78" r="2.2" fill="#2c2119"/>'
        '<path d="M81 103 C87 107, 93 107, 99 103" fill="none" stroke="#4a3626" stroke-width="1.6" stroke-linecap="round"/>'
        '</g>'
        '</svg>'
    )


def extract_existing_data(html_path: Path) -> dict:
    text = html_path.read_text(encoding="utf-8-sig")
    m = re.search(r'<script\s+id="council-data"\s+type="application/json">(.*?)</script>', text, re.DOTALL)
    if not m:
        raise ValueError(f"無法從既有 HTML 解析圓桌資料：{html_path}")
    return json.loads(m.group(1))


def merge_council_data(existing: dict, incoming: dict) -> dict:
    merged = dict(existing)
    existing_scenes = list(existing.get("scenes") or [])
    max_round = max((int(s.get("round", 1)) for s in existing_scenes), default=1)
    next_round = max_round + 1

    new_scenes = []
    for s in incoming.get("scenes") or []:
        item = dict(s)
        if not item.get("round") or int(item["round"]) <= max_round:
            item["round"] = next_round
        new_scenes.append(item)

    merged["scenes"] = existing_scenes + new_scenes
    if incoming.get("key_variables"):
        merged["key_variables"] = incoming["key_variables"]
    if incoming.get("summary"):
        merged["summary"] = incoming["summary"]
    if incoming.get("user_context") and incoming["user_context"] not in (existing.get("user_context") or ""):
        merged["user_context"] = (
            (existing.get("user_context") or "")
            + f"\n\n【第 {next_round} 回合追問】\n"
            + incoming["user_context"]
        )
    return merged


def list_available_presets(presets_dir: Path) -> tuple[list[Path], list[Path], list[Path]]:
    if not presets_dir.exists():
        return [], [], []
    all_files = sorted(
        p for p in presets_dir.iterdir()
        if p.is_file() and p.suffix.lower() in {".webp", ".png"}
    )
    males = [p for p in all_files if p.stem.startswith("m")]
    females = [p for p in all_files if p.stem.startswith("f")]
    return all_files, males, females


def prepare_advisors(data: dict, base_dir: Path, assets_dir: Path | None = None) -> None:
    if assets_dir is None:
        assets_dir = Path(__file__).resolve().parent.parent / "assets"
    presets_dir = assets_dir / "presets"
    all_presets, male_presets, female_presets = list_available_presets(presets_dir)
    used_presets: set[Path] = set()

    advisors = data.get("advisors") or []
    for idx, adv in enumerate(advisors):
        if not adv.get("color"):
            adv["color"] = DEFAULT_PALETTE[idx % len(DEFAULT_PALETTE)]

        # 第 1 層：自訂手繪半身立繪圖檔
        if not adv.get("portrait_data_uri") and adv.get("portrait_path"):
            p = Path(adv["portrait_path"])
            if not p.is_absolute():
                p = (base_dir / p).resolve()
            uri = encode_image_file(p)
            if uri:
                adv["portrait_data_uri"] = uri

        # 第 2 層：內建男女手繪去背等高半身立繪（優先比對 portrait_preset，次依 gender 不重複輪配）
        if not adv.get("portrait_data_uri") and not adv.get("portrait_svg"):
            chosen: Path | None = None
            raw_preset = str(adv.get("portrait_preset") or "").strip()
            if raw_preset:
                mapped = PRESET_ALIASES.get(raw_preset, raw_preset)
                for ext in (".webp", ".png"):
                    cand = presets_dir / f"{mapped}{ext}"
                    if cand.exists():
                        chosen = cand
                        break

            if chosen is None:
                gender = str(adv.get("gender") or "").strip().lower()
                if gender in {"f", "female", "女", "女性"} or raw_preset.startswith("f"):
                    pool = female_presets or all_presets
                elif gender in {"m", "male", "男", "男性"} or raw_preset.startswith("m"):
                    pool = male_presets or all_presets
                else:
                    pool = all_presets
                for cand in pool:
                    if cand not in used_presets:
                        chosen = cand
                        break
                if chosen is None and pool:
                    chosen = pool[idx % len(pool)]

            if chosen:
                used_presets.add(chosen)
                uri = encode_image_file(chosen)
                if uri:
                    adv["portrait_data_uri"] = uri

        # 第 3 層：最終備援 SVG 立繪
        if not adv.get("portrait_data_uri") and not adv.get("portrait_svg"):
            adv["portrait_svg"] = build_handdrawn_halfbody_svg(adv, idx)


def resolve_background_css(data: dict, base_dir: Path, assets_dir: Path) -> str:
    if data.get("background_path"):
        bp = Path(data["background_path"])
        if not bp.is_absolute():
            bp = (base_dir / bp).resolve()
        uri = encode_image_file(bp)
        if uri:
            return f'url("{uri}")'

    default_bg = assets_dir / "guild-hall-bg.webp"
    uri = encode_image_file(default_bg)
    if uri:
        return f'url("{uri}")'

    return "radial-gradient(ellipse 70% 50% at 36% 18%, #2e2116 0%, #120d09 100%)"


def resolve_ui_assets(assets_dir: Path) -> dict[str, str]:
    ui_dir = assets_dir / "ui"
    mapping = {
        "__UI_SCROLL_FRAME__": ("scroll_frame.webp", True),
        "__UI_DIALOG_FRAME__": ("dialog_frame.webp", True),
        "__UI_NAMEPLATE_RIBBON__": ("nameplate_ribbon.webp", True),
        "__UI_ICON_SHIELD__": ("icon_shield.webp", False),
        "__UI_ICON_SCROLL__": ("icon_scroll.webp", False),
        "__UI_ICON_SWORDS__": ("icon_swords.webp", False),
        "__UI_ICON_QUILL__": ("icon_quill.webp", False),
        "__UI_ICON_SCALES__": ("icon_scales.webp", False),
        "__UI_ICON_CRYSTAL__": ("icon_crystal.webp", False),
    }
    out: dict[str, str] = {}
    for token, (fname, as_css_url) in mapping.items():
        uri = encode_image_file(ui_dir / fname)
        if uri:
            out[token] = f'url("{uri}")' if as_css_url else uri
        else:
            out[token] = "none" if as_css_url else ""
    return out


def render_html(data: dict, template_path: Path, output_path: Path, base_dir: Path | None = None) -> None:
    assets_dir = template_path.parent
    template = template_path.read_text(encoding="utf-8-sig")
    title = html.escape(f"公會議事圓桌｜{data.get('topic', '多顧問討論')}")
    safe_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    bg_css = resolve_background_css(data, base_dir or output_path.parent, assets_dir)

    rendered = (
        template
        .replace("__PAGE_TITLE__", title)
        .replace("__BG_CSS_VALUE__", bg_css)
        .replace("__COUNCIL_DATA_JSON__", safe_json)
    )
    for token, val in resolve_ui_assets(assets_dir).items():
        rendered = rendered.replace(token, val)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(rendered, encoding="utf-8")


def main() -> None:
    configure_stdio()

    parser = argparse.ArgumentParser(description="將圓桌討論 JSON 渲染為 RO／天堂質感 16:9 互動 HTML")
    parser.add_argument("input_json", help="圓桌討論 JSON 檔案路徑")
    parser.add_argument("output_html", nargs="?", default=None, help="輸出 HTML 檔案路徑（預設同目錄 .html）")
    parser.add_argument("--append", default=None, help="既有圓桌 HTML 路徑：將新回合增量追加進同一議會廳")
    args = parser.parse_args()

    input_path = Path(args.input_json).resolve()
    if not input_path.exists():
        print(f"❌ 找不到輸入 JSON：{input_path}")
        sys.exit(1)

    assets_dir = Path(__file__).resolve().parent.parent / "assets"
    template_path = assets_dir / "council-room-template.html"
    if not template_path.exists():
        print(f"❌ 找不到圓桌模板：{template_path}")
        sys.exit(1)

    incoming = json.loads(input_path.read_text(encoding="utf-8-sig"))

    if args.append:
        append_path = Path(args.append).resolve()
        if not append_path.exists():
            print(f"❌ 找不到既有圓桌 HTML：{append_path}")
            sys.exit(1)
        existing = extract_existing_data(append_path)
        data = merge_council_data(existing, incoming)
        output_path = Path(args.output_html).resolve() if args.output_html else append_path
    else:
        data = incoming
        output_path = (
            Path(args.output_html).resolve()
            if args.output_html
            else input_path.with_suffix(".html")
        )

    prepare_advisors(data, input_path.parent, assets_dir)
    render_html(data, template_path, output_path, input_path.parent)

    scene_count = len(data.get("scenes") or [])
    adv_names = "、".join(a.get("name", "顧問") for a in (data.get("advisors") or []))
    print(f"✅ 經典 MMORPG 圓桌議會廳已生成：{output_path}")
    print(f"   出席顧問：{adv_names}｜共 {scene_count} 幕（內嵌實景底圖與手繪半身立繪，支援 16:9 影片匯出）")


if __name__ == "__main__":
    main()
