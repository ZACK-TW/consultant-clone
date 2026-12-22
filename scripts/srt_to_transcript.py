#!/usr/bin/env python3
"""
將 SRT / VTT 字幕檔清洗為乾淨的純文字逐字稿（支援單檔或整個資料夾批次處理）。
修正處理：
- UTF-8 BOM 與 CRLF 換行相容
- 支援 HH:MM:SS,mmm 與 VTT 無小時格式 MM:SS.mmm 時間戳
- 清除 WEBVTT 標頭、Kind/Language/STYLE/NOTE 區塊、HTML 標籤與實體
- 去除自動字幕常見的連續重複與滾動前綴重疊行
- 智慧合併中英文斷行（中文之間不插入多餘空格，英文單字之間保留空格）

用法:
    python srt_to_transcript.py <input.srt|input.vtt|資料夾> [output.txt|輸出資料夾]
"""

import html
import re
import sys
from pathlib import Path

TIMESTAMP_RE = re.compile(r"^\d{1,2}:\d{2}(?::\d{2})?[.,]\d{3}\s*-->")
CJK_CHAR_RE = re.compile(r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]")


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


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


def dedupe_rolling_lines(lines: list[str]) -> list[str]:
    """去除完全重複與 YouTube 自動字幕常見的滾動重疊前綴。"""
    deduped: list[str] = []
    for text in lines:
        if not deduped:
            deduped.append(text)
            continue
        prev = deduped[-1]
        if text == prev:
            continue
        # 若新行完全包含前一行作為前綴（滾動字幕增量展開），以更完整的新行取代前一行
        if text.startswith(prev) and len(text) > len(prev):
            deduped[-1] = text
            continue
        # 若前一行結尾與新行開頭有明顯重疊（≥8 字元），裁掉重複前綴
        max_overlap = min(len(prev), len(text))
        overlap = 0
        for k in range(max_overlap, 7, -1):
            if prev.endswith(text[:k]):
                overlap = k
                break
        if overlap:
            trimmed = text[overlap:].strip()
            if trimmed:
                deduped.append(trimmed)
            continue
        deduped.append(text)
    return deduped


def normalize_newlines(content: str) -> str:
    return re.sub(r"\r+\n", "\n", content).replace("\r", "\n")


def strip_vtt_metadata(content: str) -> str:
    """移除 WEBVTT 檔頭、STYLE / REGION / NOTE 區塊與 Kind/Language 元資料行。"""
    content = normalize_newlines(content)
    content = re.sub(r"^WEBVTT[^\n]*\n?", "", content)
    # 移除 STYLE / REGION / NOTE 區塊（直到空白行）
    content = re.sub(r"(?m)^(?:STYLE|REGION|NOTE)\b.*?(?:\n\n|\Z)", "\n", content, flags=re.DOTALL)
    # 移除頂部 Kind: / Language: 行
    content = re.sub(r"(?m)^(?:Kind|Language):.*$", "", content)
    return content


def clean_subtitle_text(content: str, is_vtt: bool = False) -> str:
    content = normalize_newlines(content)
    if is_vtt or content.lstrip().startswith("WEBVTT"):
        content = strip_vtt_metadata(content)

    texts: list[str] = []
    for raw_line in content.split("\n"):
        line = raw_line.strip()
        if not line:
            continue
        # 跳過純序號行或時間戳行
        if re.match(r"^\d+$", line) or TIMESTAMP_RE.match(line):
            continue
        # 移除時間軸內嵌標籤與 HTML 標籤（如 <00:01:02.340><c>）
        line = re.sub(r"<[^>]+>", "", line)
        line = html.unescape(line)
        # 移除 VTT 排版設定殘留
        line = re.sub(r"\b(?:align|position|line|size):[^\s]+", "", line)
        # 移除多餘空白與非斷行空白
        line = re.sub(r"\s+", " ", line).strip()
        if line:
            texts.append(line)

    deduped = dedupe_rolling_lines(texts)

    paragraphs: list[str] = []
    current: list[str] = []
    for text in deduped:
        current.append(text)
        joined = smart_join(current)
        if len(joined) >= 220 or re.search(r"[。！？.!?]$", text):
            paragraphs.append(joined)
            current = []

    if current:
        paragraphs.append(smart_join(current))

    return "\n\n".join(paragraphs)


def read_text_safe(path: Path) -> str:
    for enc in ("utf-8-sig", "utf-8", "cp950", "gb18030", "latin-1"):
        try:
            return path.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="replace")


def convert_file(input_path: Path, output_path: Path | None = None) -> tuple[Path, int, int]:
    if output_path is None:
        output_path = input_path.parent / f"{input_path.stem}_transcript.txt"
    elif output_path.is_dir():
        output_path = output_path / f"{input_path.stem}_transcript.txt"

    content = read_text_safe(input_path)
    is_vtt = input_path.suffix.lower() == ".vtt" or content.lstrip().startswith("WEBVTT")
    transcript = clean_subtitle_text(content, is_vtt=is_vtt)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(transcript, encoding="utf-8")

    char_count = len(transcript)
    para_count = len([p for p in transcript.split("\n\n") if p.strip()]) if transcript else 0
    return output_path, char_count, para_count


def main() -> None:
    configure_stdio()

    if len(sys.argv) < 2:
        print("用法: python srt_to_transcript.py <input.srt|input.vtt|資料夾> [output.txt|輸出資料夾]")
        sys.exit(1)

    input_path = Path(sys.argv[1])
    if not input_path.exists():
        print(f"❌ 路徑不存在: {input_path}")
        sys.exit(1)

    output_arg = Path(sys.argv[2]) if len(sys.argv) >= 3 else None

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
            out, chars, paras = convert_file(sub_file, output_arg)
            print(f"✅ {sub_file.name} -> {out}（{chars} 字，{paras} 段）")
    else:
        out, chars, paras = convert_file(input_path, output_arg)
        print(f"✅ 轉換完成: {out}")
        print(f"   字數: {chars}  段落數: {paras}")


if __name__ == "__main__":
    main()
