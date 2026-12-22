#!/usr/bin/env python3
"""
將 SRT / VTT 字幕檔清洗為乾淨的純文字逐字稿（支援單檔或整個資料夾批次處理）。
功能特色：
- UTF-8 BOM 與 CRLF / 異常換行相容
- 支援 HH:MM:SS,mmm 與 VTT 無小時格式 MM:SS.mmm 時間戳
- 清除 WEBVTT 標頭、Kind/Language/STYLE/NOTE 區塊、HTML 標籤與實體
- 去除自動字幕常見的連續重複與滾動前綴重疊行
- 智慧合併中英文斷行（中文之間不插入多餘空格，英文單字之間保留空格）
- 支援 --keep-timestamps 於每段開頭保留精簡時間碼（如 [14:32]），方便 YouTube 引述溯源

用法:
    python srt_to_transcript.py <input.srt|input.vtt|資料夾> [output.txt|輸出資料夾] [--keep-timestamps]
"""

import argparse
import html
import re
import sys
from pathlib import Path

TIMESTAMP_RE = re.compile(r"^(\d{1,2}:\d{2}(?::\d{2})?)[.,]\d{3}\s*-->")
CJK_CHAR_RE = re.compile(r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]")


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def normalize_newlines(content: str) -> str:
    return re.sub(r"\r+\n", "\n", content).replace("\r", "\n")


def format_short_ts(raw_ts: str) -> str:
    """將 00:14:32 精簡為 14:32，01:05:12 精簡為 1:05:12。"""
    parts = raw_ts.split(":")
    if len(parts) == 3:
        h, m, s = int(parts[0]), int(parts[1]), int(parts[2])
        if h == 0:
            return f"{m:02d}:{s:02d}"
        return f"{h}:{m:02d}:{s:02d}"
    if len(parts) == 2:
        m, s = int(parts[0]), int(parts[1])
        return f"{m:02d}:{s:02d}"
    return raw_ts


def smart_join(parts: list[str]) -> str:
    """智慧合併片段：相鄰皆為 CJK 字元時不加空格，否則保留單一空格。"""
    if not parts:
        return ""
    out = parts[0]
    for nxt in parts[1:]:
        if not nxt:
            continue
        if out and CJK_CHAR_RE.search(out[-1]) and CJK_CHAR_RE.search(nxt[0]):
            out += nxt
        else:
            out += " " + nxt
    return out


def dedupe_rolling_entries(entries: list[tuple[str | None, str]]) -> list[tuple[str | None, str]]:
    """去除完全重複與 YouTube 自動字幕常見的滾動重疊前綴，保留最早出現的時間碼。"""
    deduped: list[tuple[str | None, str]] = []
    for ts, text in entries:
        if not deduped:
            deduped.append((ts, text))
            continue
        prev_ts, prev_text = deduped[-1]
        if text == prev_text:
            continue
        if text.startswith(prev_text) and len(text) > len(prev_text):
            deduped[-1] = (prev_ts or ts, text)
            continue
        max_overlap = min(len(prev_text), len(text))
        overlap = 0
        for k in range(max_overlap, 7, -1):
            if prev_text.endswith(text[:k]):
                overlap = k
                break
        if overlap:
            trimmed = text[overlap:].strip()
            if trimmed:
                deduped.append((ts, trimmed))
            continue
        deduped.append((ts, text))
    return deduped


def strip_vtt_metadata(content: str) -> str:
    """移除 WEBVTT 檔頭、STYLE / REGION / NOTE 區塊與 Kind/Language 元資料行。"""
    content = normalize_newlines(content)
    content = re.sub(r"^WEBVTT[^\n]*\n?", "", content)
    content = re.sub(r"(?m)^(?:STYLE|REGION|NOTE)\b.*?(?:\n\n|\Z)", "\n", content, flags=re.DOTALL)
    content = re.sub(r"(?m)^(?:Kind|Language):.*$", "", content)
    return content


def clean_subtitle_text(content: str, is_vtt: bool = False, keep_timestamps: bool = False) -> str:
    content = normalize_newlines(content)
    if is_vtt or content.lstrip().startswith("WEBVTT"):
        content = strip_vtt_metadata(content)

    entries: list[tuple[str | None, str]] = []
    current_ts: str | None = None

    for raw_line in content.split("\n"):
        line = raw_line.strip()
        if not line:
            continue
        ts_match = TIMESTAMP_RE.match(line)
        if ts_match:
            current_ts = format_short_ts(ts_match.group(1))
            continue
        if re.match(r"^\d+$", line):
            continue
        line = re.sub(r"<[^>]+>", "", line)
        line = html.unescape(line)
        line = re.sub(r"\b(?:align|position|line|size):[^\s]+", "", line)
        line = re.sub(r"\s+", " ", line).strip()
        if line:
            entries.append((current_ts, line))

    deduped = dedupe_rolling_entries(entries)

    paragraphs: list[str] = []
    current_texts: list[str] = []
    para_ts: str | None = None

    for ts, text in deduped:
        if not current_texts:
            para_ts = ts
        current_texts.append(text)
        joined = smart_join(current_texts)
        if len(joined) >= 220 or re.search(r"[。！？.!?]$", text):
            prefix = f"[{para_ts}] " if (keep_timestamps and para_ts) else ""
            paragraphs.append(prefix + joined)
            current_texts = []
            para_ts = None

    if current_texts:
        prefix = f"[{para_ts}] " if (keep_timestamps and para_ts) else ""
        paragraphs.append(prefix + smart_join(current_texts))

    return "\n\n".join(paragraphs)


def read_text_safe(path: Path) -> str:
    for enc in ("utf-8-sig", "utf-8", "cp950", "gb18030", "latin-1"):
        try:
            return path.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="replace")


def convert_file(
    input_path: Path,
    output_path: Path | None = None,
    keep_timestamps: bool = False,
) -> tuple[Path, int, int]:
    if output_path is None:
        output_path = input_path.parent / f"{input_path.stem}_transcript.txt"
    elif output_path.is_dir():
        output_path = output_path / f"{input_path.stem}_transcript.txt"

    content = read_text_safe(input_path)
    is_vtt = input_path.suffix.lower() == ".vtt" or content.lstrip().startswith("WEBVTT")
    transcript = clean_subtitle_text(content, is_vtt=is_vtt, keep_timestamps=keep_timestamps)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(transcript, encoding="utf-8")

    char_count = len(transcript)
    para_count = len([p for p in transcript.split("\n\n") if p.strip()]) if transcript else 0
    return output_path, char_count, para_count


def main() -> None:
    configure_stdio()

    parser = argparse.ArgumentParser(description="將 SRT / VTT 字幕清洗為純文字逐字稿")
    parser.add_argument("input_path", help="單一字幕檔（.srt/.vtt）或包含字幕的資料夾")
    parser.add_argument("output_path", nargs="?", default=None, help="輸出文字檔或資料夾（可選）")
    parser.add_argument(
        "--keep-timestamps",
        action="store_true",
        help="於每段開頭保留影片時間碼（如 [14:32]），方便 YouTube 訪談／演講／授課溯源",
    )
    args = parser.parse_args()

    input_path = Path(args.input_path)
    if not input_path.exists():
        print(f"❌ 路徑不存在: {input_path}")
        sys.exit(1)

    output_arg = Path(args.output_path) if args.output_path else None

    if input_path.is_dir():
        sub_files = sorted(
            p for p in input_path.iterdir()
            if p.is_file() and p.suffix.lower() in {".srt", ".vtt"}
        )
        if not sub_files:
            print(f"⚠️ 目錄中找不到 .srt 或 .vtt 檔案: {input_path}")
            sys.exit(1)
        if output_arg:
            output_arg.mkdir(parents=True, exist_ok=True)
        for sub_file in sub_files:
            out, chars, paras = convert_file(sub_file, output_arg, keep_timestamps=args.keep_timestamps)
            print(f"✅ {sub_file.name} -> {out}（{chars} 字，{paras} 段）")
    else:
        out, chars, paras = convert_file(input_path, output_arg, keep_timestamps=args.keep_timestamps)
        print(f"✅ 轉換完成: {out}")
        print(f"   字數: {chars}  段落數: {paras}")


if __name__ == "__main__":
    main()
