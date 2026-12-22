#!/usr/bin/env python3
"""
圓桌會議視覺化渲染腳本（零外部依賴，支援 Windows / macOS / Linux）。
將結構化圓桌 JSON 注入暖暗書房風模板，輸出單一可離線開啟的 16:9 互動 HTML 會議室：
- 優先將顧問手繪半身圖檔（portrait_path）轉為 Base64 內嵌，確保離線分享絕不破圖
- 無手繪圖檔時，自動生成「鋼筆線稿＋暖水彩暈染」風格的手繪半身 SVG 立繪
- 支援 --append 讀取既有圓桌 HTML，將新回合對話增量追加進同一間會議室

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
    "#7ca8a0",  # 沉靜松石青
    "#c97a63",  # 紅木赤陶
]


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def encode_portrait_file(img_path: Path) -> str | None:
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
    """
    生成鋼筆素描＋暖色水彩暈染質感的手繪半身 SVG 立繪。
    依 advisor.portrait_style（glasses / hair / attire / prop）與代表色自動變化，避免千人一面。
    """
    accent = advisor.get("color") or DEFAULT_PALETTE[idx % len(DEFAULT_PALETTE)]
    style = advisor.get("portrait_style") or {}
    glasses = bool(style.get("glasses", idx == 0))
    attire = style.get("attire", ["suit", "turtleneck", "blazer"][idx % 3])
    hair_style = style.get("hair", ["parted", "swept", "wavy"][idx % 3])
    uid = f"sk{idx}_{abs(hash(advisor.get('id', str(idx)))) % 9999}"

    # 頭髮輪廓變化（鋼筆手繪線條）
    if hair_style == "swept":
        hair_path = (
            '<path d="M56 54 C54 31, 72 22, 92 24 C108 26, 118 38, 114 56 '
            'C109 44, 98 37, 84 38 C71 39, 62 45, 56 54 Z" '
            'fill="#2b2119" stroke="#e9dcc7" stroke-width="1.4" stroke-linecap="round"/>'
        )
    elif hair_style == "wavy":
        hair_path = (
            '<path d="M54 62 C50 38, 63 22, 85 22 C108 22, 120 38, 116 64 '
            'C112 52, 106 42, 95 39 C82 36, 66 42, 54 62 Z" '
            'fill="#2a2018" stroke="#e9dcc7" stroke-width="1.4" stroke-linecap="round"/>'
        )
    else:
        hair_path = (
            '<path d="M57 52 C56 32, 70 23, 86 23 C104 23, 115 34, 113 53 '
            'C107 43, 98 38, 86 38 C74 38, 63 43, 57 52 Z" '
            'fill="#2f251d" stroke="#e9dcc7" stroke-width="1.4" stroke-linecap="round"/>'
            '<path d="M68 29 C76 34, 92 34, 102 31" fill="none" stroke="#b9a892" stroke-width="1" opacity="0.55"/>'
        )

    glasses_svg = ""
    if glasses:
        glasses_svg = (
            f'<g stroke="{accent}" stroke-width="1.7" fill="rgba(240,231,216,0.08)">'
            '<rect x="65" y="55" width="16" height="10" rx="3.5"/>'
            '<rect x="89" y="55" width="16" height="10" rx="3.5"/>'
            '<line x1="81" y1="60" x2="89" y2="60"/>'
            '</g>'
        )

    # 服飾半身肩線變化（古典戰略 RPG 議會服飾＋金線鑲邊）
    if attire == "turtleneck":
        torso_svg = (
            f'<path d="M22 170 C27 125, 48 111, 71 106 L74 95 L96 95 L99 106 '
            f'C122 111, 143 125, 148 170 Z" fill="#241a14" stroke="{accent}" stroke-width="2"/>'
            f'<path d="M28 170 C36 135, 56 122, 85 122 C114 122, 134 135, 142 170" fill="none" stroke="{accent}" stroke-width="1.3" opacity="0.65"/>'
            '<path d="M72 98 C80 105, 90 105, 98 98" fill="none" stroke="#f0e2c8" stroke-width="1.4" opacity="0.78"/>'
            f'<circle cx="85" cy="116" r="4" fill="{accent}" stroke="#fff1cc" stroke-width="1"/>'
        )
    elif attire == "blazer":
        torso_svg = (
            f'<path d="M20 170 C26 124, 47 110, 72 105 L85 132 L98 105 '
            f'C123 110, 144 124, 150 170 Z" fill="#271c15" stroke="{accent}" stroke-width="2"/>'
            '<path d="M72 105 L85 135 L98 105" fill="#3e2f23" stroke="#f2e4ca" stroke-width="1.4"/>'
            f'<path d="M58 112 L75 144 M112 112 L95 144" stroke="{accent}" stroke-width="1.5" opacity="0.82"/>'
            f'<path d="M36 126 L56 120 M134 126 L114 120" stroke="{accent}" stroke-width="2.2" stroke-linecap="round" opacity="0.75"/>'
        )
    else:
        torso_svg = (
            f'<path d="M20 170 C25 123, 47 110, 72 105 L85 135 L98 105 '
            f'C123 110, 145 123, 150 170 Z" fill="#211812" stroke="{accent}" stroke-width="2"/>'
            '<polygon points="74,106 85,135 96,106" fill="#ebe0ca" opacity="0.9"/>'
            f'<polygon points="82,114 88,114 86,143 84,143" fill="{accent}" opacity="0.95"/>'
            '<path d="M62 110 L77 142 M108 110 L93 142" stroke="#f2e4ca" stroke-width="1.3" opacity="0.72"/>'
            f'<path d="M34 128 C44 122, 54 120, 62 122 M136 128 C126 122, 116 120, 108 122" fill="none" stroke="{accent}" stroke-width="1.6" opacity="0.7"/>'
        )

    return (
        f'<svg viewBox="0 0 170 170" xmlns="http://www.w3.org/2000/svg" aria-label="{html.escape(advisor.get("name", "顧問"))}">'
        '<defs>'
        f'<radialGradient id="wash_{uid}" cx="50%" cy="36%" r="60%">'
        f'<stop offset="0%" stop-color="{accent}" stop-opacity="0.34"/>'
        '<stop offset="68%" stop-color="#241b14" stop-opacity="0.16"/>'
        '<stop offset="100%" stop-color="#120d09" stop-opacity="0"/>'
        '</radialGradient>'
        f'<filter id="ink_{uid}" x="-5%" y="-5%" width="110%" height="110%">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.042" numOctaves="2" result="noise"/>'
        '<feDisplacementMap in="SourceGraphic" in2="noise" scale="1.3" xChannelSelector="R" yChannelSelector="G"/>'
        '</filter>'
        '</defs>'
        f'<rect width="170" height="170" fill="url(#wash_{uid})"/>'
        # RPG 角色背後古典羅盤／紋章光環
        f'<circle cx="85" cy="68" r="58" fill="none" stroke="{accent}" stroke-width="1.1" stroke-dasharray="6 4" opacity="0.38"/>'
        f'<circle cx="85" cy="68" r="46" fill="none" stroke="#f5dfa4" stroke-width="0.7" opacity="0.22"/>'
        f'<path d="M85 6 L88 15 L85 18 L82 15 Z" fill="{accent}" opacity="0.55"/>'
        f'<g filter="url(#ink_{uid})">'
        # 半身肩部與服裝
        f'{torso_svg}'
        # 頸部與暖色手繪臉部輪廓
        '<path d="M76 89 L76 108 C80 112, 90 112, 94 108 L94 89 Z" fill="#cfb99e" stroke="#3b2c20" stroke-width="1.2"/>'
        '<path d="M60 54 C60 36, 70 28, 85 28 C100 28, 110 36, 110 54 C110 73, 100 92, 85 94 C70 92, 60 73, 60 54 Z" '
        'fill="#dcc7ab" stroke="#3b2c20" stroke-width="1.6"/>'
        # 手繪陰影素描斜線（臉頰側光感）
        '<path d="M98 62 L106 68 M96 70 L105 76 M93 78 L101 83" stroke="#6c523b" stroke-width="1" opacity="0.45"/>'
        # 髮型
        f'{hair_path}'
        # 簡筆五官（溫潤書房插畫感）
        '<path d="M68 53 C72 51, 76 51, 79 53 M91 53 C94 51, 98 51, 102 53" fill="none" stroke="#3b2c20" stroke-width="1.5" stroke-linecap="round"/>'
        '<circle cx="73.5" cy="60" r="2" fill="#2c2119"/>'
        '<circle cx="96.5" cy="60" r="2" fill="#2c2119"/>'
        '<path d="M85 59 L83.5 70 L87.5 71" fill="none" stroke="#5c4532" stroke-width="1.3" stroke-linecap="round"/>'
        '<path d="M77 79 C82 82.5, 88 82.5, 93 79" fill="none" stroke="#4a3626" stroke-width="1.5" stroke-linecap="round"/>'
        f'{glasses_svg}'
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
        merged["user_context"] = (existing.get("user_context") or "") + f"\n\n【第 {next_round} 回合追問】\n" + incoming["user_context"]
    return merged


def prepare_advisors(data: dict, base_dir: Path) -> None:
    advisors = data.get("advisors") or []
    for idx, adv in enumerate(advisors):
        if not adv.get("color"):
            adv["color"] = DEFAULT_PALETTE[idx % len(DEFAULT_PALETTE)]

        # 優先內嵌使用者或分身提供的手繪半身圖檔
        if not adv.get("portrait_data_uri") and adv.get("portrait_path"):
            p = Path(adv["portrait_path"])
            if not p.is_absolute():
                p = (base_dir / p).resolve()
            uri = encode_portrait_file(p)
            if uri:
                adv["portrait_data_uri"] = uri

        # 無手繪圖檔時生成鋼筆水彩風手繪半身 SVG
        if not adv.get("portrait_data_uri") and not adv.get("portrait_svg"):
            adv["portrait_svg"] = build_handdrawn_halfbody_svg(adv, idx)


def render_html(data: dict, template_path: Path, output_path: Path) -> None:
    template = template_path.read_text(encoding="utf-8-sig")
    title = html.escape(f"私人董事會圓桌｜{data.get('topic', '多顧問討論')}")
    safe_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

    rendered = template.replace("__PAGE_TITLE__", title).replace("__COUNCIL_DATA_JSON__", safe_json)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(rendered, encoding="utf-8")


def main() -> None:
    configure_stdio()

    parser = argparse.ArgumentParser(description="將圓桌討論 JSON 渲染為暖暗書房風 16:9 互動 HTML")
    parser.add_argument("input_json", help="圓桌討論 JSON 檔案路徑")
    parser.add_argument("output_html", nargs="?", default=None, help="輸出 HTML 檔案路徑（預設同目錄 .html）")
    parser.add_argument("--append", default=None, help="既有圓桌 HTML 路徑：將新回合增量追加進同一會議室")
    args = parser.parse_args()

    input_path = Path(args.input_json).resolve()
    if not input_path.exists():
        print(f"❌ 找不到輸入 JSON：{input_path}")
        sys.exit(1)

    template_path = Path(__file__).resolve().parent.parent / "assets" / "council-room-template.html"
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

    prepare_advisors(data, input_path.parent)
    render_html(data, template_path, output_path)

    scene_count = len(data.get("scenes") or [])
    adv_names = "、".join(a.get("name", "顧問") for a in (data.get("advisors") or []))
    print(f"✅ 圓桌會議室已生成：{output_path}")
    print(f"   出席顧問：{adv_names}｜共 {scene_count} 幕（支援 16:9 劇院播映與影片匯出）")


if __name__ == "__main__":
    main()
