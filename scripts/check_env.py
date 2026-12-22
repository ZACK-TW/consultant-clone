#!/usr/bin/env python3
"""
前置環境檢測腳本（支援 Windows / macOS / Linux）。
檢測顧問分身技能所需與可選之本機工具，輸出環境狀態、安裝效益、不安裝的影響與官方可信安裝渠道。
本腳本僅做唯讀檢測，絕不會私自安裝任何軟體。

用法:
    python check_env.py [--json]
"""

import argparse
import importlib.metadata
import importlib.util
import json
import platform
import shutil
import subprocess
import sys


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def get_cmd_version(cmd: list[str]) -> str | None:
    exe = shutil.which(cmd[0])
    if not exe:
        return None
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=5)
        out = (proc.stdout or proc.stderr or "").strip().splitlines()
        return out[0][:80] if out else "已安裝"
    except Exception:
        return "已安裝"


def check_playwright() -> tuple[bool, str]:
    if importlib.util.find_spec("playwright") is None:
        return False, "未安裝"
    try:
        ver = importlib.metadata.version("playwright")
        return True, f"playwright {ver}"
    except Exception:
        return True, "已安裝"


def official_install_hint(tool: str, os_name: str) -> str:
    hints = {
        "python": {
            "Windows": "官方網站 https://www.python.org/downloads/ 或 winget install Python.Python.3.12",
            "Darwin": "官方網站 https://www.python.org/downloads/ 或 brew install python",
            "Linux": "系統官方套件庫（如 sudo apt install python3）或 https://www.python.org/downloads/",
        },
        "yt-dlp": {
            "Windows": "pip install -U yt-dlp 或 winget install yt-dlp.yt-dlp（官方 GitHub: https://github.com/yt-dlp/yt-dlp）",
            "Darwin": "pip install -U yt-dlp 或 brew install yt-dlp（官方 GitHub: https://github.com/yt-dlp/yt-dlp）",
            "Linux": "pip install -U yt-dlp（官方 GitHub: https://github.com/yt-dlp/yt-dlp）",
        },
        "ffmpeg": {
            "Windows": "winget install Gyan.FFmpeg（官方網站: https://ffmpeg.org/）",
            "Darwin": "brew install ffmpeg（官方網站: https://ffmpeg.org/）",
            "Linux": "系統官方套件庫（如 sudo apt install ffmpeg）或 https://ffmpeg.org/",
        },
        "playwright": {
            "Windows": "pip install playwright 後執行 playwright install chromium（官方 GitHub: https://github.com/microsoft/playwright-python）",
            "Darwin": "pip install playwright 後執行 playwright install chromium（官方 GitHub: https://github.com/microsoft/playwright-python）",
            "Linux": "pip install playwright 後執行 playwright install chromium（官方 GitHub: https://github.com/microsoft/playwright-python）",
        },
    }
    return hints[tool].get(os_name, hints[tool]["Linux"])


def collect_report() -> dict:
    os_name = platform.system()
    py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    py_ok = sys.version_info >= (3, 10)

    ytdlp_ver = get_cmd_version(["yt-dlp", "--version"])
    ffmpeg_ver = get_cmd_version(["ffmpeg", "-version"])
    pw_ok, pw_ver = check_playwright()

    tools = [
        {
            "name": "Python 3.10+",
            "level": "建議安裝",
            "installed": py_ok,
            "version": f"Python {py_ver}",
            "benefit": "自動化執行字幕清洗、研究彙整、圓桌 HTML 渲染與 11 項品質溯源檢核腳本。",
            "without_impact": "不安裝仍可正常執行本技能，但需改由 AI 手動整理摘要表與人工逐項核對品質清單。",
            "official_source": official_install_hint("python", os_name),
        },
        {
            "name": "yt-dlp",
            "level": "可選（YouTube 字幕用）",
            "installed": ytdlp_ver is not None,
            "version": ytdlp_ver or "未安裝",
            "benefit": "一鍵從 YouTube 訪談、公開演講與授課影片下載字幕，並保留時間碼清洗為純文字逐字稿。",
            "without_impact": "不安裝時無法自動抓取 YouTube 字幕，將改以網路搜尋公開逐字稿，或請使用者自行提供 .srt/.vtt 字幕檔案。",
            "official_source": official_install_hint("yt-dlp", os_name),
        },
        {
            "name": "ffmpeg",
            "level": "可選（影音／16:9 MP4 用）",
            "installed": ffmpeg_ver is not None,
            "version": ffmpeg_ver or "未安裝",
            "benefit": "將圓桌各幕合成為 1920x1080 16:9 H.264 MP4 影片，或處理本機影音檔。",
            "without_impact": "不安裝時無法以指令輸出 MP4，仍可直接開啟 HTML 會議室並使用瀏覽器內建「16:9 劇院錄製」功能。",
            "official_source": official_install_hint("ffmpeg", os_name),
        },
        {
            "name": "playwright",
            "level": "可選（16:9 MP4 自動擷取用）",
            "installed": pw_ok,
            "version": pw_ver,
            "benefit": "以 1920x1080 無頭瀏覽器精準擷取暖暗書房圓桌 HTML 各幕，搭配 ffmpeg 一鍵輸出高畫質 MP4。",
            "without_impact": "不安裝仍可正常開啟互動式圓桌 HTML，並以瀏覽器內建「🎬 16:9 劇院模式＋⏺ 錄製 16:9 影片」按鈕取得影片。",
            "official_source": official_install_hint("playwright", os_name),
        },
    ]

    missing_optional = [t["name"] for t in tools if not t["installed"]]
    return {
        "os": f"{os_name} ({platform.release()})",
        "tools": tools,
        "missing": missing_optional,
        "ready_core": py_ok,
    }


def main() -> None:
    configure_stdio()

    parser = argparse.ArgumentParser(description="檢測顧問分身技能所需與可選本機環境")
    parser.add_argument("--json", action="store_true", help="以 JSON 格式輸出檢測結果")
    args = parser.parse_args()

    report = collect_report()
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        sys.exit(0)

    print(f"## 環境檢測報告（系統：{report['os']}）\n")
    print("| 工具 | 層級 | 狀態 | 安裝效益 | 不安裝的影響與替代方案 |")
    print("|---|---|---|---|---|")
    for t in report["tools"]:
        status = f"✅ {t['version']}" if t["installed"] else "❌ 未安裝"
        print(f"| {t['name']} | {t['level']} | {status} | {t['benefit']} | {t['without_impact']} |")

    missing = [t for t in report["tools"] if not t["installed"]]
    if missing:
        print("\n### 待確認項目（未獲使用者同意前請勿自動安裝）")
        for t in missing:
            print(f"- **{t['name']}**：官方可信渠道 → {t['official_source']}")
        print("\n👉 請詢問使用者是否需要安裝上述工具；若暫不安裝，直接採用對應替代方案繼續流程。")
    else:
        print("\n✅ 所有建議與可選工具皆已就緒，可直接進入下一步。")


if __name__ == "__main__":
    main()
