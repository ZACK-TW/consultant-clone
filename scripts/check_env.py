#!/usr/bin/env python3
"""
前置環境檢測腳本（支援 Windows / macOS / Linux）。
檢測顧問分身技能所需與可選之本機工具，輸出環境狀態、安裝效益、不安裝的影響與官方可信安裝渠道。
本腳本僅做唯讀檢測，絕不會私自安裝任何軟體。

用法:
    python check_env.py [--json]
"""

import argparse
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
    }
    return hints[tool].get(os_name, hints[tool]["Linux"])


def collect_report() -> dict:
    os_name = platform.system()
    py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    py_ok = sys.version_info >= (3, 10)

    ytdlp_ver = get_cmd_version(["yt-dlp", "--version"])
    ffmpeg_ver = get_cmd_version(["ffmpeg", "-version"])

    tools = [
        {
            "name": "Python 3.10+",
            "level": "建議安裝",
            "installed": py_ok,
            "version": f"Python {py_ver}",
            "benefit": "自動化執行字幕清洗、研究彙整摘要表與 9 項品質自檢腳本。",
            "without_impact": "不安裝仍可正常執行本技能，但需改由 AI 手動整理研究摘要表與人工逐項核對品質清單。",
            "official_source": official_install_hint("python", os_name),
        },
        {
            "name": "yt-dlp",
            "level": "可選（YouTube 字幕用）",
            "installed": ytdlp_ver is not None,
            "version": ytdlp_ver or "未安裝",
            "benefit": "一鍵從 YouTube 訪談、公開演講與授課影片下載官方／自動字幕，搭配腳本直接清洗為純文字逐字稿。",
            "without_impact": "不安裝時無法自動抓取 YouTube 字幕，將改以網路搜尋公開逐字稿，或請使用者自行提供 .srt/.vtt 字幕檔案。",
            "official_source": official_install_hint("yt-dlp", os_name),
        },
        {
            "name": "ffmpeg",
            "level": "可選（本機影音用）",
            "installed": ffmpeg_ver is not None,
            "version": ffmpeg_ver or "未安裝",
            "benefit": "處理本機影音檔案轉換與抽取音軌（供語音轉錄使用）。",
            "without_impact": "僅影響本機無字幕影音檔案的前處理；一般文字、文章與字幕流程完全不受影響。",
            "official_source": official_install_hint("ffmpeg", os_name),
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
