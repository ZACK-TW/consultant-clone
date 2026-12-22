#!/usr/bin/env bash
# 相容包裝腳本：呼叫跨平台 download_subtitles.py（修復舊版 /tmp/.ytdlp_marker 缺陷）
# 用法: ./download_subtitles.sh <Video_URL> [輸出目錄] [--clean]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if command -v python3 >/dev/null 2>&1; then
    exec python3 "$SCRIPT_DIR/download_subtitles.py" "$@"
elif command -v python >/dev/null 2>&1; then
    exec python "$SCRIPT_DIR/download_subtitles.py" "$@"
else
    echo "❌ 找不到 python3 或 python，請先安裝 Python 3.10+" >&2
    exit 1
fi
