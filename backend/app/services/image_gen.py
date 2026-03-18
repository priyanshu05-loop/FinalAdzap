from PIL import Image, ImageDraw, ImageFont
import io
import random
import logging

logger = logging.getLogger(__name__)

# Gradient color palettes for fallback ad cards
PALETTES = [
    ("#1a1a2e", "#16213e", "#0f3460"),  # Deep blue
    ("#2d1b69", "#11998e", "#38ef7d"),  # Purple-teal
    ("#0f0c29", "#302b63", "#24243e"),  # Dark purple
    ("#373b44", "#4286f4", "#373b44"),  # Blue gradient
    ("#1f4037", "#99f2c8", "#1f4037"),  # Green
    ("#c94b4b", "#4b134f", "#c94b4b"),  # Red-purple
]


def create_ad_card(
    headline: str,
    description: str,
    cta: str,
    palette_index: int = -1,
) -> bytes:
    """
    Create a styled advertisement card as PNG bytes using Pillow.
    Used as fallback when Gemini image generation is unavailable.
    """
    # Canvas
    W, H = 1080, 1080
    img = Image.new("RGB", (W, H), color="#0A0F1E")
    draw = ImageDraw.Draw(img)

    # Pick palette
    if palette_index < 0:
        palette = random.choice(PALETTES)
    else:
        palette = PALETTES[palette_index % len(PALETTES)]

    top_color = palette[0]
    mid_color = palette[1]

    # Draw gradient background via bands
    for y in range(H):
        ratio = y / H
        r1, g1, b1 = _hex_to_rgb(top_color)
        r2, g2, b2 = _hex_to_rgb(mid_color)
        r = int(r1 + (r2 - r1) * ratio)
        g = int(g1 + (g2 - g1) * ratio)
        b = int(b1 + (b2 - b1) * ratio)
        draw.line([(0, y), (W, y)], fill=(r, g, b))

    # Decorative circles
    for cx, cy, rad, alpha in [
        (900, 150, 250, 30),
        (100, 900, 200, 25),
        (540, 540, 350, 15),
    ]:
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        od.ellipse(
            [cx - rad, cy - rad, cx + rad, cy + rad],
            fill=(*_hex_to_rgb(palette[2]), alpha),
        )
        img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
        draw = ImageDraw.Draw(img)

    # Try to load system fonts
    try:
        font_headline = ImageFont.truetype("arial.ttf", 72)
        font_desc = ImageFont.truetype("arial.ttf", 36)
        font_cta = ImageFont.truetype("arialbd.ttf", 40)
    except Exception:
        font_headline = ImageFont.load_default()
        font_desc = font_headline
        font_cta = font_headline

    # Headline
    _draw_text_wrapped(draw, headline.upper(), W // 2, 360, font_headline, "#FFFFFF", W - 120)

    # Divider line
    draw.rectangle([(W // 2 - 60, 510), (W // 2 + 60, 516)], fill="#FFFFFF")

    # Description
    _draw_text_wrapped(draw, description, W // 2, 580, font_desc, "#CCCCDD", W - 160)

    # CTA Button
    btn_w, btn_h = 320, 80
    bx = W // 2 - btn_w // 2
    by = 800
    draw.rounded_rectangle([bx, by, bx + btn_w, by + btn_h], radius=40, fill="#FFFFFF")
    cta_bbox = draw.textbbox((0, 0), cta, font=font_cta)
    cta_w = cta_bbox[2] - cta_bbox[0]
    cta_h = cta_bbox[3] - cta_bbox[1]
    draw.text(
        (W // 2 - cta_w // 2, by + btn_h // 2 - cta_h // 2),
        cta,
        font=font_cta,
        fill=_hex_to_rgb(palette[0]),
    )

    # AdZap watermark
    try:
        font_wm = ImageFont.truetype("arial.ttf", 22)
    except Exception:
        font_wm = ImageFont.load_default()
    draw.text((W // 2 - 40, H - 60), "⚡ AdZap", font=font_wm, fill="#FFFFFF55")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _draw_text_wrapped(draw, text, cx, cy, font, color, max_width):
    """Draw centered, word-wrapped text."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = (current + " " + word).strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)

    line_height = draw.textbbox((0, 0), "A", font=font)[3] + 12
    total_h = line_height * len(lines)
    y = cy - total_h // 2

    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        lw = bbox[2] - bbox[0]
        draw.text((cx - lw // 2, y), line, font=font, fill=color)
        y += line_height


def _hex_to_rgb(h: str) -> tuple:
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))
