#!/usr/bin/env python3
"""
RO／天堂風綠幕半身立繪自動去背與等高標準化工具（支援 Windows / macOS / Linux）。
將 #00FF00 綠幕手繪半身立繪去背、抑制邊緣綠邊，並統一標準化至 420x560 等高畫布
（頭頂齊平、腰部貼齊底邊），確保 2–3 位人物在圓桌畫面中完全等高對齊。

用法:
    python prepare_portrait.py <input.jpg|png> <output.webp|png>
"""

from collections import deque
from pathlib import Path
import sys

try:
    import numpy as np
    from PIL import Image, ImageFilter
except ImportError:
    print("❌ 執行綠幕去背與等高標準化需要 Pillow 與 numpy（pip install pillow numpy）")
    sys.exit(1)

CANVAS_W = 420
CANVAS_H = 560
TOP_MARGIN = 14


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def key_and_normalize(src_path: Path, dst_path: Path) -> tuple[int, int]:
    img = Image.open(src_path).convert("RGBA")
    w, h = img.size
    if h > 720:
        img = img.resize((int(w * 720 / h), 720), Image.Resampling.LANCZOS)

    arr = np.array(img, dtype=np.int16)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    green_excess = g - np.maximum(r, b)

    is_bg_cand = (g > 110) & (green_excess > 45)
    H, W = is_bg_cand.shape
    # 純螢光綠內孔（例如手臂間隙、鏡片邊緣）直接納入去背，同時避開衣飾上的深綠寶石
    bg_mask = (g > 175) & (green_excess > 95)

    q: deque[tuple[int, int]] = deque()
    for y in range(H):
        for x in range(W):
            if bg_mask[y, x]:
                q.append((y, x))

    for x in range(W):
        for y in (0, H - 1):
            if is_bg_cand[y, x] and not bg_mask[y, x]:
                bg_mask[y, x] = True
                q.append((y, x))
    for y in range(H):
        for x in (0, W - 1):
            if is_bg_cand[y, x] and not bg_mask[y, x]:
                bg_mask[y, x] = True
                q.append((y, x))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < H and 0 <= nx < W and not bg_mask[ny, nx] and is_bg_cand[ny, nx]:
                bg_mask[ny, nx] = True
                q.append((ny, nx))

    alpha = np.where(bg_mask, 0, 255).astype(np.uint8)
    bg_img = Image.fromarray(bg_mask.astype(np.uint8) * 255)
    dilated = np.array(bg_img.filter(ImageFilter.MaxFilter(5))) > 0
    fringe = dilated & (~bg_mask)
    fringe_green = np.clip(green_excess, 0, 255)

    alpha_f = alpha.astype(np.float32)
    mask_fringe = fringe & (fringe_green > 20)
    alpha_f[mask_fringe] = np.clip(255 - fringe_green[mask_fringe] * 3.8, 0, 255)

    out = arr.copy()
    max_rb = np.maximum(r, b)
    out[:, :, 1] = np.where(fringe & (g > max_rb), max_rb, g)
    out[:, :, 3] = alpha_f.astype(np.uint8)

    cut = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
    bbox = cut.getbbox()
    if bbox:
        # 緊密裁切四周與上下空白，確保頭頂與腰底皆能精準貼齊等高基準線
        cut = cut.crop(bbox)

    # 等高標準化至固定 420x560：頭頂統一對齊 TOP_MARGIN，腰部貼齊底邊
    target_h = CANVAS_H - TOP_MARGIN
    scale = min(target_h / cut.height, (CANVAS_W - 8) / cut.width)
    # 若肩寬略寬導致高度略低，改以高度優先等高並溫和置中裁切極側邊，確保所有人物頭頂完全齊平
    if cut.height * scale < target_h * 0.94:
        scale = target_h / cut.height

    new_w = max(1, int(round(cut.width * scale)))
    new_h = max(1, int(round(cut.height * scale)))
    resized = cut.resize((new_w, new_h), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    paste_x = (CANVAS_W - new_w) // 2
    paste_y = CANVAS_H - new_h
    canvas.paste(resized, (paste_x, paste_y), resized)

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    if dst_path.suffix.lower() == ".webp":
        canvas.save(dst_path, "WEBP", quality=86, method=6)
    else:
        canvas.save(dst_path, "PNG", optimize=True)

    return canvas.size


def main() -> None:
    configure_stdio()
    if len(sys.argv) < 3:
        print("用法: python prepare_portrait.py <input.jpg|png> <output.webp|png>")
        sys.exit(1)
    src = Path(sys.argv[1]).resolve()
    dst = Path(sys.argv[2]).resolve()
    if not src.exists():
        print(f"❌ 檔案不存在：{src}")
        sys.exit(1)
    size = key_and_normalize(src, dst)
    print(f"✅ 已去背並等高標準化：{dst}（{size[0]}x{size[1]}，{dst.stat().st_size} bytes）")


if __name__ == "__main__":
    main()
