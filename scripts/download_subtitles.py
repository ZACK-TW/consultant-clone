#!/usr/bin/env python3
"""
跨平台影片字幕下載腳本（支援 Windows / macOS / Linux）。
依序嘗試：繁體中文人工字幕 → 簡體中文人工字幕 → 英文人工字幕 → 自動生成字幕。
透過下載前後目錄快照精準鎖定新檔案，並可選擇自動轉為乾淨純文字逐字稿。

用法:
    python download_subtitles.py <Video_URL> [輸出目錄] [--clean]

範例:
    python download_subtitles.py "https://www.youtube.com/watch?v=xxxxx" ./references/sources/transcripts --clean
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from srt_to_transcript import convert_file


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def list_sub_files(directory: Path) -> dict[Path, float]:
    exts = {".srt", ".vtt"}
    return {
        p: p.stat().st_mtime
        for p in directory.iterdir()
        if p.is_file() and p.suffix.lower() in exts
    }


def detect_new_files(before: dict[Path, float], directory: Path) -> list[Path]:
    after = list_sub_files(directory)
    changed = [
        p for p, mtime in after.items()
        if p not in before or mtime > before[p]
    ]
    return sorted(changed, key=lambda p: p.stat().st_mtime, reverse=True)


def run_yt_dlp(url: str, output_dir: Path, auto: bool, langs: str) -> list[Path]:
    before = list_sub_files(output_dir)
    cmd = [
        "yt-dlp",
        "--skip-download",
        "--sub-langs", langs,
        "--sub-format", "srt/vtt/best",
        "--write-auto-subs" if auto else "--write-subs",
        "-o", str(output_dir / "%(title).120B.%(ext)s"),
        url,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    new_files = detect_new_files(before, output_dir)
    if new_files:
        return new_files
    if proc.returncode != 0 and proc.stderr.strip():
        last_line = proc.stderr.strip().splitlines()[-1]
        print(f"   （嘗試 {langs} 未取得字幕：{last_line}）")
    return []


def main() -> None:
    configure_stdio()

    parser = argparse.ArgumentParser(description="從影片連結下載字幕（需安裝 yt-dlp）")
    parser.add_argument("url", help="影片 URL（YouTube 等 yt-dlp 支援平台）")
    parser.add_argument("output_dir", nargs="?", default=".", help="輸出目錄（預設為目前目錄）")
    parser.add_argument("--clean", action="store_true", help="下載後自動轉為乾淨純文字逐字稿")
    parser.add_argument(
        "--keep-timestamps",
        action="store_true",
        help="搭配 --clean 使用，於每段開頭保留影片時間碼（如 [14:32]）",
    )
    args = parser.parse_args()

    if not shutil.which("yt-dlp"):
        print("❌ 找不到 yt-dlp。請先告知使用者影響並確認是否安裝，再透過官方渠道安裝：")
        print("   - pip install -U yt-dlp")
        print("   - Windows: winget install yt-dlp.yt-dlp")
        print("   - macOS: brew install yt-dlp")
        print("   - 官方 GitHub: https://github.com/yt-dlp/yt-dlp")
        sys.exit(1)

    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    attempts = [
        ("人工字幕（繁體中文優先）", False, "zh-Hant,zh-TW,zh-HK"),
        ("人工字幕（簡體中文）", False, "zh-Hans,zh-CN,zh"),
        ("人工字幕（英文）", False, "en,en-US,en-GB"),
        ("自動生成字幕（中／英文）", True, "zh-Hant,zh-TW,zh-Hans,zh,en"),
    ]

    downloaded: list[Path] = []
    for label, is_auto, langs in attempts:
        print(f">>> 嘗試下載 {label}...")
        downloaded = run_yt_dlp(args.url, output_dir, is_auto, langs)
        if downloaded:
            break

    if not downloaded:
        print("❌ 未找到任何可用字幕（若為無字幕影片，建議使用本機語音轉錄工具或改尋公開文字逐字稿）")
        sys.exit(1)

    for sub_path in downloaded:
        print(f"✅ 下載成功: {sub_path}")
        if args.clean:
            out_txt, char_count, para_count = convert_file(
                sub_path,
                keep_timestamps=args.keep_timestamps,
            )
            print(f"🧹 已清洗為逐字稿: {out_txt}（{char_count} 字，{para_count} 段）")


if __name__ == "__main__":
    main()
