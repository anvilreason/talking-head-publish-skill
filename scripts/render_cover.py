#!/usr/bin/env python3
"""
Parameterized Talking-Head Cover Renderer (v2.10.0)
Supports:
  - vertical   : 3:4  (1080 x 1440) — Douyin, Xiaohongshu, WeChat Channels, Kuaishou, Weibo, Baijiahao vertical
  - horizontal : 4:3  (1440 x 1080) — Zhihu, Toutiao, Penguin, Sohu, Baijiahao main, CSDN
  - widescreen : 16:9 (1920 x 1080) — YouTube & Bilibili dedicated cover (centered headlines, 36px top/bottom gap)

Design guarantees (v2.10.0):
  - 100% native sharp photo background (NEVER blurs, pads, or dims the headline area).
  - Strict horizontal subject centering (50%) and headroom-preserving default vertical framing (~1 fist above head + upper body).
  - Strict 1:1 square typography proportion (Noto Sans CJK SC Black) with thick black outline.
  - Privacy-safe by design: zero hardcoded user paths, names, or credentials.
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


def build_safe_zone_svg(mode: str, border_px: int, inner_w: int, inner_h: int, width: int, height: int) -> str:
    """Optional visual debug overlay highlighting reference border/badge guides."""
    if mode == "vertical":
        top_y = 36
        bot_y = inner_h - 160
        return f"""
      <rect x="0" y="0" width="{inner_w}" height="{top_y}" fill="rgba(255,40,40,0.22)" stroke="#FF4444" stroke-dasharray="14 8" stroke-width="3"/>
      <text x="24" y="{top_y + 32}" fill="#FFFFFF" font-size="26" font-weight="700">TOP 36px GAP（3:4 实测黄金顶距）</text>
      <rect x="0" y="{bot_y}" width="{inner_w}" height="{inner_h - bot_y}" fill="rgba(255,40,40,0.22)" stroke="#FF4444" stroke-dasharray="14 8" stroke-width="3"/>
      <text x="24" y="{bot_y + 44}" fill="#FFFFFF" font-size="26" font-weight="700">BOTTOM 12.85%（避开播放量角标）</text>"""
    if mode == "widescreen":
        gap = 36
        return f"""
      <rect x="0" y="0" width="{inner_w}" height="{gap}" fill="rgba(255,40,40,0.22)" stroke="#FF4444" stroke-dasharray="14 8" stroke-width="3"/>
      <text x="24" y="{gap + 30}" fill="#FFFFFF" font-size="24" font-weight="700">TOP 36px GAP（居中对齐，对齐 3:4 上距）</text>
      <rect x="0" y="{inner_h - gap}" width="{inner_w}" height="{gap}" fill="rgba(255,40,40,0.22)" stroke="#FF4444" stroke-dasharray="14 8" stroke-width="3"/>
      <text x="24" y="{inner_h - gap - 12}" fill="#FFFFFF" font-size="24" font-weight="700">BOTTOM 36px GAP（居中对齐，最大化露上半身）</text>"""
    top_pct, bot_pct = 0.10, 0.12
    top_y = max(0, int(height * top_pct) - border_px)
    bot_y = min(inner_h, inner_h - max(0, int(height * bot_pct) - border_px))
    return f"""
      <rect x="0" y="0" width="{inner_w}" height="{top_y}" fill="rgba(255,40,40,0.22)" stroke="#FF4444" stroke-dasharray="14 8" stroke-width="3"/>
      <text x="24" y="{max(34, top_y - 12)}" fill="#FFFFFF" font-size="26" font-weight="700">TOP {int(top_pct * 100)}% SAFE ZONE</text>
      <rect x="0" y="{bot_y}" width="{inner_w}" height="{inner_h - bot_y}" fill="rgba(255,40,40,0.22)" stroke="#FF4444" stroke-dasharray="14 8" stroke-width="3"/>
      <text x="24" y="{bot_y + 38}" fill="#FFFFFF" font-size="26" font-weight="700">BOTTOM {int(bot_pct * 100)}% SAFE ZONE</text>"""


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
    face_y_vertical: str = "24%",
    face_y_horizontal: str = "22%",
    face_y_widescreen: str = "22%",
    max_kb: int | None = None,
    chrome_path: str | None = None,
    debug_safe_zone: bool = False,
) -> dict:
    if not os.path.isfile(image_path):
        raise FileNotFoundError(f"Input image not found: {image_path}")

    ext = os.path.splitext(image_path)[1].lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext or 'png'}"
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")

    top_markup = build_tspan_markup(top_text, highlight, text_fill, highlight_fill)
    bottom_markup = build_tspan_markup(bottom_text, highlight, text_fill, highlight_fill)

    headline_fit_script = ""
    if mode == "vertical":
        # 3:4 (1080x1440) Douyin-grid calibrated golden ratio (v2.10.0):
        # - Top headline inked outline strictly 36px below top inner blue border (~4.7% outer top).
        # - Bottom headline inked outline bottom at ~12.85% from outer bottom (160px inner gap, clears Douyin play badge).
        # - Both headlines dynamically scale font-size via live SVG getBBox() to span full width (24px side margin),
        #   preserving exact font family & 1:1 square glyph proportion with proportional black outline.
        width, height = 1080, 1440
        border_px = 20
        inner_w, inner_h = width - border_px * 2, height - border_px * 2
        top_size = calc_font_size(top_text, base_size=140, max_chars_full=6.8)
        bottom_size = calc_font_size(bottom_text, base_size=140, max_chars_full=7.0)
        obj_pos = f"50% {face_y_vertical}"
        svg_texts = f"""
      <text id="topText" x="{inner_w // 2}" y="180" text-anchor="middle" class="headline" font-size="{top_size}" stroke-width="{stroke_width}" letter-spacing="1">{top_markup}</text>
      <text id="botText" x="{inner_w // 2}" y="{inner_h - 190}" text-anchor="middle" class="headline" font-size="{bottom_size}" stroke-width="{stroke_width}" letter-spacing="1">{bottom_markup}</text>"""
        headline_fit_script = f"""
  <script>
    (function fitVerticalHeadlines() {{
      const innerW = {inner_w};
      const innerH = {inner_h};
      const sidePad = 24;
      const maxSize = 210;
      const minSize = 68;

      function fitWidth(el) {{
        let size = 140;
        for (let i = 0; i < 4; i++) {{
          const sw = Math.max(14, Math.min(26, Math.round(size * 0.14)));
          el.setAttribute('font-size', String(size));
          el.setAttribute('stroke-width', String(sw));
          const bbox = el.getBBox();
          const targetW = innerW - sidePad * 2 - sw;
          if (bbox.width > 0) {{
            size = Math.max(minSize, Math.min(maxSize, Math.floor(size * (targetW / bbox.width))));
          }}
        }}
        const finalSw = Math.max(14, Math.min(26, Math.round(size * 0.14)));
        el.setAttribute('font-size', String(size));
        el.setAttribute('stroke-width', String(finalSw));
        return {{ size, sw: finalSw }};
      }}

      // Top headline: 36px black-outline gap below top inner blue border (~4.72% outer top)
      const topEl = document.getElementById('topText');
      if (topEl) {{
        const topFit = fitWidth(topEl);
        const topBox = topEl.getBBox();
        const curY = parseFloat(topEl.getAttribute('y'));
        const inkedTop = topBox.y + topFit.size * 0.30 - topFit.sw / 2;
        const desiredTopGap = 36;
        topEl.setAttribute('y', String(Math.round(curY + (desiredTopGap - inkedTop))));
      }}

      // Bottom headline: inked bottom outline at ~12.85% from outer bottom (160px inner gap)
      const botEl = document.getElementById('botText');
      if (botEl) {{
        const botFit = fitWidth(botEl);
        const botBox = botEl.getBBox();
        const curY = parseFloat(botEl.getAttribute('y'));
        const inkedBottom = botBox.y + botBox.height - botFit.size * 0.16 + botFit.sw / 2;
        const desiredBottomGap = 160;
        botEl.setAttribute('y', String(Math.round(curY + ((innerH - desiredBottomGap) - inkedBottom))));
      }}
    }})();
  </script>"""
    elif mode == "horizontal":
        # 4:3 (1440x1080) centered subject with headroom & upper body (v2.10.0):
        # - Reserve top >= 10% and bottom >= 12% to clear corner tags and duration/play badges.
        width, height = 1440, 1080
        border_px = 22
        inner_w, inner_h = width - border_px * 2, height - border_px * 2
        top_size = calc_font_size(top_text, base_size=130, max_chars_full=7.4)
        bottom_size = calc_font_size(bottom_text, base_size=130, max_chars_full=7.4)
        obj_pos = f"50% {face_y_horizontal}"
        svg_texts = f"""
      <text x="64" y="210" text-anchor="start" class="headline" font-size="{top_size}" stroke-width="{stroke_width}" letter-spacing="2">{top_markup}</text>
      <text x="{inner_w - 64}" y="{inner_h - 144}" text-anchor="end" class="headline" font-size="{bottom_size}" stroke-width="{stroke_width}" letter-spacing="1">{bottom_markup}</text>"""
    elif mode == "widescreen":
        # Dedicated 16:9 cover for YouTube & Bilibili (v2.10.0 Scheme A unified standard):
        # - Subject strictly horizontally centered (50%), exposing upper body with ~1-fist headroom.
        # - Both top and bottom headlines horizontally CENTERED with >= 260px side clearance.
        # - Both top and bottom headlines locked to exact 36px inked-outline gap from top/bottom inner blue border
        #   (matching 3:4 vertical top gap, maximizing clean center space for the portrait).
        width, height = 1920, 1080
        border_px = 22
        inner_w, inner_h = width - border_px * 2, height - border_px * 2
        top_size = calc_font_size(top_text, base_size=142, max_chars_full=8.0)
        bottom_size = calc_font_size(bottom_text, base_size=138, max_chars_full=8.5)
        obj_pos = f"50% {face_y_widescreen}"
        svg_texts = f"""
      <text id="topText" x="{inner_w // 2}" y="180" text-anchor="middle" class="headline" font-size="{top_size}" stroke-width="{stroke_width}" letter-spacing="2">{top_markup}</text>
      <text id="botText" x="{inner_w // 2}" y="{inner_h - 80}" text-anchor="middle" class="headline" font-size="{bottom_size}" stroke-width="{stroke_width}" letter-spacing="1">{bottom_markup}</text>"""
        headline_fit_script = f"""
  <script>
    (function fitWidescreenHeadlines() {{
      const innerW = {inner_w};
      const innerH = {inner_h};
      const sidePad = 260;
      const desiredGap = 36;
      const minSize = 84;

      function clampWidth(el, initSize) {{
        let size = initSize;
        for (let i = 0; i < 4; i++) {{
          const sw = Math.max(14, Math.min(24, Math.round(size * 0.135)));
          el.setAttribute('font-size', String(size));
          el.setAttribute('stroke-width', String(sw));
          const bbox = el.getBBox();
          const maxW = innerW - sidePad * 2 - sw;
          if (bbox.width > maxW && bbox.width > 0) {{
            size = Math.max(minSize, Math.floor(size * (maxW / bbox.width)));
          }} else {{
            break;
          }}
        }}
        const finalSw = Math.max(14, Math.min(24, Math.round(size * 0.135)));
        el.setAttribute('font-size', String(size));
        el.setAttribute('stroke-width', String(finalSw));
        return {{ size, sw: finalSw }};
      }}

      // Top headline: centered, inked top strictly 36px below top inner blue border
      const topEl = document.getElementById('topText');
      if (topEl) {{
        const topFit = clampWidth(topEl, {top_size});
        const topBox = topEl.getBBox();
        const curY = parseFloat(topEl.getAttribute('y'));
        const inkedTop = topBox.y + topFit.size * 0.30 - topFit.sw / 2;
        topEl.setAttribute('y', String(Math.round(curY + (desiredGap - inkedTop))));
      }}

      // Bottom headline: centered, inked bottom strictly 36px above bottom inner blue border
      const botEl = document.getElementById('botText');
      if (botEl) {{
        const botFit = clampWidth(botEl, {bottom_size});
        const botBox = botEl.getBBox();
        const curY = parseFloat(botEl.getAttribute('y'));
        const inkedBottom = botBox.y + botBox.height - botFit.size * 0.16 + botFit.sw / 2;
        botEl.setAttribute('y', String(Math.round(curY + ((innerH - desiredGap) - inkedBottom))));
      }}
    }})();
  </script>"""
    else:
        raise ValueError(f"Unsupported mode: {mode}. Use 'vertical', 'horizontal', or 'widescreen'.")

    if debug_safe_zone:
        svg_texts = build_safe_zone_svg(mode, border_px, inner_w, inner_h, width, height) + svg_texts

    # Strict 1:1 square character proportion (NO scaleY vertical stretching, ZERO background blur!)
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
  </div>{headline_fit_script}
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
    parser.add_argument("--image", required=True, help="Path to portrait photo (must be beauty-graded, eyes open, natural expression, headroom preserved).")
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
    parser.add_argument(
        "--debug-safe-zone",
        action="store_true",
        help="Draw dashed red top/bottom UI guide overlays for visual verification.",
    )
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
        face_y_vertical=args.face_y_vertical or cover_cfg.get("faceYVertical", "24%"),
        face_y_horizontal=args.face_y_horizontal or cover_cfg.get("faceYHorizontal", "22%"),
        face_y_widescreen=args.face_y_widescreen or cover_cfg.get("faceYWidescreen", "22%"),
        max_kb=effective_max_kb,
        chrome_path=args.chrome,
        debug_safe_zone=args.debug_safe_zone,
    )
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
