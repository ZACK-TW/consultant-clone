#!/usr/bin/env python3
"""
圓桌會議 16:9（1920x1080）MP4 影片匯出腳本（支援 Windows / macOS / Linux）。
先透過無頭瀏覽器（Playwright Chromium）以 1920x1080 逐幕擷取暖暗書房風 HTML 的純淨劇院畫面，
再以 ffmpeg 串接平滑淡入淡出轉場（xfade），輸出相容 YouTube／簡報／手機的 H.264 MP4 影片。
亦支援選擇性掛載旁白或背景音樂音軌（--audio）。

環境需求（執行前請先以 check_env.py 檢測並獲使用者同意再由官方渠道安裝）：
- Python 套件 playwright + chromium 瀏覽器
- ffmpeg

用法:
    python export_council_video.py <council.html|council.json> [output.mp4] [--audio bgm.mp3] [--fade 0.5]
"""

import argparse
import importlib.util
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from render_council import (
    prepare_advisors,
    render_html,
)
import json


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def check_dependencies() -> None:
    missing = []
    if importlib.util.find_spec("playwright") is None:
        missing.append(
            "playwright（官方渠道：pip install playwright && playwright install chromium，"
            "來源：https://github.com/microsoft/playwright-python）"
        )
    if not shutil.which("ffmpeg"):
        missing.append(
            "ffmpeg（官方渠道：https://ffmpeg.org/、Windows: winget install Gyan.FFmpeg、macOS: brew install ffmpeg）"
        )
    if missing:
        print("❌ 匯出 16:9 MP4 缺少以下選用工具（未獲使用者同意前請勿自動安裝）：")
        for item in missing:
            print(f"   - {item}")
        print("\n💡 免安裝替代方案：直接以瀏覽器開啟圓桌 HTML，點擊右上角「🎬 16:9 劇院模式」與「⏺ 錄製 16:9 影片」。")
        sys.exit(1)


def capture_scenes(html_path: Path, frames_dir: Path, default_duration: float) -> list[tuple[Path, float]]:
    from playwright.sync_api import sync_playwright

    captured: list[tuple[Path, float]] = []
    file_url = html_path.resolve().as_uri() + "?stage=1&scene=0"

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        page.goto(file_url, wait_until="load")
        page.wait_for_timeout(250)

        scene_count = page.evaluate("window.__COUNCIL_API__ ? window.__COUNCIL_API__.getSceneCount() : 0")
        if not scene_count or scene_count <= 0:
            browser.close()
            raise RuntimeError("無法從圓桌 HTML 讀取任何場景（scenes 為空）")

        for idx in range(scene_count):
            page.evaluate("(i) => window.__COUNCIL_API__.goToScene(i)", idx)
            page.wait_for_timeout(220)
            dur = page.evaluate("(i) => window.__COUNCIL_API__.getSceneDuration(i)", idx)
            dur_val = max(2.0, float(dur or default_duration))
            frame_path = frames_dir / f"scene_{idx:03d}.png"
            page.screenshot(path=str(frame_path), full_page=False)
            captured.append((frame_path, dur_val))
            print(f"   📸 已擷取第 {idx + 1}/{scene_count} 幕（{dur_val:.1f} 秒）")

        browser.close()
    return captured


def assemble_mp4(
    frames: list[tuple[Path, float]],
    output_mp4: Path,
    fade_sec: float,
    fps: int,
    audio_path: Path | None,
) -> None:
    cmd = ["ffmpeg", "-y"]
    for img_path, dur in frames:
        cmd.extend(["-loop", "1", "-t", f"{dur:.2f}", "-i", str(img_path)])

    audio_idx = None
    if audio_path:
        audio_idx = len(frames)
        cmd.extend(["-i", str(audio_path)])

    n = len(frames)
    if n == 1:
        filter_complex = f"[0:v]fps={fps},format=yuv420p[vout]"
        total_dur = frames[0][1]
    else:
        chains: list[str] = []
        for i in range(n):
            chains.append(f"[{i}:v]fps={fps},format=yuv420p,setsar=1[v{i}]")

        prev = "v0"
        offset = frames[0][1] - fade_sec
        for i in range(1, n):
            out_label = "vout" if i == n - 1 else f"x{i}"
            safe_offset = max(0.2, offset)
            chains.append(
                f"[{prev}][v{i}]xfade=transition=fade:duration={fade_sec:.2f}:offset={safe_offset:.2f}[{out_label}]"
            )
            prev = out_label
            offset = safe_offset + frames[i][1] - fade_sec

        filter_complex = ";".join(chains)
        total_dur = offset + fade_sec

    cmd.extend(["-filter_complex", filter_complex, "-map", "[vout]"])

    if audio_idx is not None:
        fade_out_start = max(0.0, total_dur - 1.2)
        cmd.extend([
            "-map", f"{audio_idx}:a",
            "-af", f"afade=t=out:st={fade_out_start:.2f}:d=1.2",
            "-c:a", "aac", "-b:a", "192k",
            "-shortest",
        ])

    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd.extend([
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-r", str(fps),
        "-movflags", "+faststart",
        str(output_mp4),
    ])

    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        err_tail = "\n".join(proc.stderr.strip().splitlines()[-12:])
        raise RuntimeError(f"ffmpeg 合成影片失敗：\n{err_tail}")


def main() -> None:
    configure_stdio()

    parser = argparse.ArgumentParser(description="將圓桌討論 HTML 或 JSON 匯出為 1920x1080 16:9 MP4 影片")
    parser.add_argument("source", help="已渲染的圓桌 HTML 檔或圓桌 JSON 檔")
    parser.add_argument("output_mp4", nargs="?", default=None, help="輸出 MP4 路徑（預設同目錄 .mp4）")
    parser.add_argument("--audio", default=None, help="可選：掛載旁白或背景音樂音檔（.mp3/.wav/.m4a）")
    parser.add_argument("--fade", type=float, default=0.5, help="幕與幕之間淡入淡出秒數（預設 0.5）")
    parser.add_argument("--fps", type=int, default=30, help="影格率（預設 30）")
    parser.add_argument("--default-duration", type=float, default=6.0, help="單幕預設停留秒數（預設 6.0）")
    args = parser.parse_args()

    src_path = Path(args.source).resolve()
    if not src_path.exists():
        print(f"❌ 找不到來源檔案：{src_path}")
        sys.exit(1)

    audio_path = Path(args.audio).resolve() if args.audio else None
    if audio_path and not audio_path.exists():
        print(f"❌ 找不到指定音檔：{audio_path}")
        sys.exit(1)

    check_dependencies()

    output_mp4 = (
        Path(args.output_mp4).resolve()
        if args.output_mp4
        else src_path.with_suffix(".mp4")
    )

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        html_path = src_path

        if src_path.suffix.lower() == ".json":
            template_path = Path(__file__).resolve().parent.parent / "assets" / "council-room-template.html"
            data = json.loads(src_path.read_text(encoding="utf-8-sig"))
            prepare_advisors(data, src_path.parent)
            html_path = tmp_dir / "stage.html"
            render_html(data, template_path, html_path)

        print(">>> 正在以 1920x1080（16:9）擷取圓桌各幕畫面...")
        frames = capture_scenes(html_path, tmp_dir, args.default_duration)

        print(">>> 正在以 ffmpeg 合成 16:9 MP4 影片...")
        assemble_mp4(frames, output_mp4, max(0.1, args.fade), args.fps, audio_path)

    print(f"✅ 16:9 圓桌影片匯出完成：{output_mp4}")


if __name__ == "__main__":
    main()
