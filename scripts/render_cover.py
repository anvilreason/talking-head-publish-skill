#!/usr/bin/env python3
"""
Parameterized Talking-Head Cover Renderer
Supports:
  - vertical   : 3:4  (1080 x 1440) — Douyin, Xiaohongshu, WeChat Channels, Kuaishou, Weibo, Baijiahao vertical
  - horizontal : 4:3  (1440 x 1080) — Zhihu, Toutiao, Penguin, Sohu, Baijiahao main, CSDN
  - widescreen : 16:9 (1920 x 1080) — YouTube & Bilibili dedicated cover (bottom-right duration-badge safe)

Generates high-CTR video covers matching a clean rounded-border + centered portrait +
ultra-bold black-outlined yellow/red typography aesthetic using Chrome Headless + SVG.

Privacy-safe by design: contains zero hardcoded user paths, names, or credentials.
"""

import argparse
import base64
import html
import json
import os
import shutil
import subprocess
import sys
import tempfile


DEFAULT_CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome",
    "chromium",
    "chromium-browser",
]


def find_chrome(custom_path: str | None = None) -> str:
    if custom_path and os.path.exists(custom_path):
        return custom_path
    for candidate in DEFAULT_CHROME_CANDIDATES:
        if os.path.exists(candidate):
            return candidate
        resolved = shutil.which(candidate)
        if resolved:
            return resolved
    raise FileNotFoundError(
        "Google Chrome or Chromium not found. Install Chrome or pass --chrome /path/to/chrome."
    )


def build_tspan_markup(text: str, highlight: str | None, fill: str, highlight_fill: str) -> str:
    if not highlight or highlight not in text:
        return f'<tspan fill="{fill}">{html.escape(text)}</tspan>'
    parts = text.split(highlight)
    out = []
    for i, part in enumerate(parts):
        if part:
            out.append(f'<tspan fill="{fill}">{html.escape(part)}</tspan>')
        if i < len(parts) - 1:
            out.append(f'<tspan fill="{highlight_fill}">{html.escape(highlight)}</tspan>')
    return "".join(out)


def calc_font_size(text: str, base_size: int, max_chars_full: float, min_size: int = 92) -> int:
    # Weighted visual width: CJK = 1.0, ASCII/digits/dot = 0.62
    visual_len = sum(0.62 if ord(ch) < 128 else 1.0 for ch in text)
    if visual_len <= max_chars_full:
        return base_size
    scaled = int(base_size * (max_chars_full / visual_len))
    return max(min_size, scaled)


def maybe_compress_cover(png_path: str, output_path: str, max_kb: int | None) -> str:
    """Convert to JPEG if output_path ends with .jpg/.jpeg or exceeds max_kb."""
    abs_out = os.path.abspath(output_path)
    want_jpg = abs_out.lower().endswith((".jpg", ".jpeg"))
    size_kb = os.path.getsize(png_path) / 1024.0

    if not want_jpg and (max_kb is None or size_kb <= max_kb):
        if os.path.abspath(png_path) != abs_out:
            shutil.move(png_path, abs_out)
        return abs_out

    target_jpg = abs_out if want_jpg else os.path.splitext(abs_out)[0] + ".jpg"
    sips = shutil.which("sips")

    # Try Pillow first if available, else macOS sips
    try:
        from PIL import Image  # type: ignore

        img = Image.open(png_path).convert("RGB")
        for quality in (92, 86, 80, 74, 68):
            img.save(target_jpg, format="JPEG", quality=quality, optimize=True)
            if max_kb is None or (os.path.getsize(target_jpg) / 1024.0) <= max_kb:
                break
        if os.path.abspath(png_path) != target_jpg and os.path.exists(png_path):
            os.remove(png_path)
        return target_jpg
    except ImportError:
        pass

    if sips:
        for quality in ("92", "85", "78", "70"):
            subprocess.run(
                [sips, "-s", "format", "jpeg", "-s", "formatOptions", quality, png_path, "--out", target_jpg],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            if max_kb is None or (os.path.getsize(target_jpg) / 1024.0) <= max_kb:
                break
        if os.path.abspath(png_path) != target_jpg and os.path.exists(png_path):
            os.remove(png_path)
        return target_jpg

    # Fallback: keep PNG if neither Pillow nor sips is installed
    if os.path.abspath(png_path) != abs_out:
        shutil.move(png_path, abs_out)
    return abs_out


def render_cover(
    image_path: str,
    output_path: str,
    top_text: str,
    bottom_text: str,
    mode: str = "vertical",
    highlight: str | None = None,
    border_color: str = "#67BBFB",
    text_fill: str = "#FFE936",
    highlight_fill: str = "#FF2620",
    font_family: str = '"Noto Sans CJK SC Black", "Noto Sans SC", "Source Han Sans SC", sans-serif',
    stroke_width: int = 19,
    face_y_vertical: str = "44%",
    face_y_horizontal: str = "62%",
    face_y_widescreen: str = "36%",
    max_kb: int | None = None,
    chrome_path: str | None = None,
) -> dict:
    if not os.path.isfile(image_path):
        raise FileNotFoundError(f"Input image not found: {image_path}")

    ext = os.path.splitext(image_path)[1].lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext or 'png'}"
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")

    top_markup = build_tspan_markup(top_text, highlight, text_fill, highlight_fill)
    bottom_markup = build_tspan_markup(bottom_text, highlight, text_fill, highlight_fill)

    if mode == "vertical":
        width, height = 1080, 1440
        border_px = 20
        inner_w, inner_h = width - border_px * 2, height - border_px * 2
        top_size = calc_font_size(top_text, base_size=148, max_chars_full=6.2)
        bottom_size = calc_font_size(bottom_text, base_size=140, max_chars_full=6.5)
        obj_pos = f"50% {face_y_vertical}"
        svg_texts = f"""
      <text x="{inner_w // 2}" y="164" text-anchor="middle" class="headline" font-size="{top_size}" stroke-width="{stroke_width}" letter-spacing="2">{top_markup}</text>
      <text x="{inner_w // 2}" y="{inner_h - 66}" text-anchor="middle" class="headline" font-size="{bottom_size}" stroke-width="{stroke_width}" letter-spacing="1">{bottom_markup}</text>"""
    elif mode == "horizontal":
        width, height = 1440, 1080
        border_px = 22
        inner_w, inner_h = width - border_px * 2, height - border_px * 2
        top_size = calc_font_size(top_text, base_size=144, max_chars_full=6.8)
        bottom_size = calc_font_size(bottom_text, base_size=144, max_chars_full=6.8)
        obj_pos = f"50% {face_y_horizontal}"
        svg_texts = f"""
      <text x="44" y="164" text-anchor="start" class="headline" font-size="{top_size}" stroke-width="{stroke_width}" letter-spacing="2">{top_markup}</text>
      <text x="{inner_w - 44}" y="{inner_h - 62}" text-anchor="end" class="headline" font-size="{bottom_size}" stroke-width="{stroke_width}" letter-spacing="1">{bottom_markup}</text>"""
    elif mode == "widescreen":
        # Dedicated 16:9 cover for YouTube & Bilibili:
        # Centered headlines keep >= 260px clear on both left/right edges,
        # avoiding YouTube/Bilibili bottom-right duration badges AND Bilibili 16:10 PC crop.
        width, height = 1920, 1080
        border_px = 22
        inner_w, inner_h = width - border_px * 2, height - border_px * 2
        top_size = calc_font_size(top_text, base_size=156, max_chars_full=7.6)
        bottom_size = calc_font_size(bottom_text, base_size=148, max_chars_full=7.6)
        obj_pos = f"50% {face_y_widescreen}"
        svg_texts = f"""
      <text x="{inner_w // 2}" y="174" text-anchor="middle" class="headline" font-size="{top_size}" stroke-width="{stroke_width}" letter-spacing="2">{top_markup}</text>
      <text x="{inner_w // 2}" y="{inner_h - 62}" text-anchor="middle" class="headline" font-size="{bottom_size}" stroke-width="{stroke_width}" letter-spacing="1">{bottom_markup}</text>"""
    else:
        raise ValueError(f"Unsupported mode: {mode}. Use 'vertical', 'horizontal', or 'widescreen'.")

    # Strict 1:1 square character proportion (NO scaleY vertical stretching!)
    html_content = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{ width: {width}px; height: {height}px; overflow: hidden; background: #FFFFFF; }}
  .card {{
    position: relative; width: {width}px; height: {height}px;
    border-radius: 36px; border: {border_px}px solid {border_color};
    overflow: hidden; background: #1a2634;
  }}
  .photo {{
    width: 100%; height: 100%; object-fit: cover; object-position: {obj_pos}; display: block;
  }}
  svg.overlay {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
  .headline {{
    font-family: {font_family};
    font-weight: 900;
    paint-order: stroke fill;
    stroke: #000000;
    stroke-linejoin: round;
    stroke-linecap: round;
    filter: drop-shadow(0px 5px 4px rgba(0,0,0,0.45));
  }}
</style>
</head>
<body>
  <div class="card">
    <img class="photo" src="data:{mime};base64,{b64}" />
    <svg class="overlay" viewBox="0 0 {inner_w} {inner_h}" xmlns="http://www.w3.org/2000/svg">{svg_texts}
    </svg>
  </div>
</body>
</html>
"""

    chrome = find_chrome(chrome_path)
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(html_content)
        tmp_html = tmp.name

    with tempfile.NamedTemporaryFile("wb", suffix=".png", delete=False) as tmp_png_f:
        tmp_png = tmp_png_f.name

    try:
        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                f"--window-size={width},{height}",
                f"--screenshot={tmp_png}",
                f"file://{tmp_html}",
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        final_path = maybe_compress_cover(tmp_png, output_path, max_kb=max_kb)
    finally:
        if os.path.exists(tmp_html):
            os.remove(tmp_html)
        if os.path.exists(tmp_png) and os.path.abspath(tmp_png) != os.path.abspath(output_path):
            try:
                os.remove(tmp_png)
            except OSError:
                pass

    return {
        "ok": True,
        "mode": mode,
        "width": width,
        "height": height,
        "sizeBytes": os.path.getsize(final_path),
        "output": os.path.abspath(final_path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render 3:4 vertical, 4:3 horizontal, or 16:9 widescreen (YouTube/Bilibili) video cover."
    )
    parser.add_argument("--image", required=True, help="Path to portrait photo.")
    parser.add_argument("--top", required=True, help="Top headline text.")
    parser.add_argument("--bottom", required=True, help="Bottom headline text.")
    parser.add_argument("--output", required=True, help="Output PNG or JPG path.")
    parser.add_argument(
        "--mode",
        choices=["vertical", "horizontal", "widescreen"],
        default="vertical",
        help="Cover orientation: vertical (3:4), horizontal (4:3), or widescreen (16:9 for YouTube & Bilibili).",
    )
    parser.add_argument("--highlight", default=None, help="Optional substring to highlight in red.")
    parser.add_argument("--config", default=None, help="Optional JSON config file (e.g. config.local.json).")
    parser.add_argument("--border-color", default=None)
    parser.add_argument("--text-fill", default=None)
    parser.add_argument("--highlight-fill", default=None)
    parser.add_argument("--font-family", default=None)
    parser.add_argument("--stroke-width", type=int, default=None)
    parser.add_argument("--face-y-vertical", default=None)
    parser.add_argument("--face-y-horizontal", default=None)
    parser.add_argument("--face-y-widescreen", default=None)
    parser.add_argument(
        "--max-kb",
        type=int,
        default=None,
        help="Optional max file size in KB (e.g. 1950 for YouTube 2MB thumbnail limit; auto-converts to JPEG if exceeded).",
    )
    parser.add_argument("--chrome", default=None)
    args = parser.parse_args()

    cover_cfg = {}
    if args.config and os.path.isfile(args.config):
        with open(args.config, "r", encoding="utf-8") as f:
            cover_cfg = json.load(f).get("cover", {})

    effective_max_kb = args.max_kb
    if effective_max_kb is None and args.mode == "widescreen":
        effective_max_kb = cover_cfg.get("widescreenMaxKb", 1950)

    result = render_cover(
        image_path=args.image,
        output_path=args.output,
        top_text=args.top,
        bottom_text=args.bottom,
        mode=args.mode,
        highlight=args.highlight,
        border_color=args.border_color or cover_cfg.get("borderColor", "#67BBFB"),
        text_fill=args.text_fill or cover_cfg.get("textFill", "#FFE936"),
        highlight_fill=args.highlight_fill or cover_cfg.get("highlightFill", "#FF2620"),
        font_family=args.font_family or cover_cfg.get("fontFamily", '"Noto Sans CJK SC Black", "Noto Sans SC", "Source Han Sans SC", sans-serif'),
        stroke_width=args.stroke_width or cover_cfg.get("strokeWidth", 19),
        face_y_vertical=args.face_y_vertical or cover_cfg.get("faceYVertical", "44%"),
        face_y_horizontal=args.face_y_horizontal or cover_cfg.get("faceYHorizontal", "62%"),
        face_y_widescreen=args.face_y_widescreen or cover_cfg.get("faceYWidescreen", "36%"),
        max_kb=effective_max_kb,
        chrome_path=args.chrome,
    )
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
