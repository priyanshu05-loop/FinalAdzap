from PIL import Image, ImageDraw, ImageFont
import io
import logging
import random

logger = logging.getLogger(__name__)


PALETTES = [
    ("#0D0D1A", "#1A1A3E", "#7C3AED", "#A855F7"),
    ("#0A1628", "#0F2D5A", "#0EA5E9", "#38BDF8"),
    ("#0F1A12", "#1A3A22", "#22C55E", "#86EFAC"),
    ("#1A0A0A", "#3A1010", "#EF4444", "#F87171"),
    ("#0A0A1A", "#1A1A2E", "#F59E0B", "#FCD34D"),
    ("#0D1117", "#1C2333", "#EC4899", "#F9A8D4"),
]


def _hex(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return (int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


def _font(size: int, bold: bool = False):
    candidates = (
        ["arialbd.ttf", "DejaVuSans-Bold.ttf", "arial.ttf", "DejaVuSans.ttf"]
        if bold
        else ["arial.ttf", "DejaVuSans.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
    )
    for name in candidates:
        try:
            return ImageFont.truetype(name, max(1, size))
        except Exception:
            continue
    return ImageFont.load_default()


def _pick_badge() -> str:
    return random.choice(
        [
            "NEW ARRIVAL",
            "HOT DEAL",
            "LIMITED OFFER",
            "BEST VALUE",
            "TRENDING NOW",
            "POPULAR PICK",
        ]
    )


def _find_best_text_zone(img: Image.Image, subject_bbox) -> str:
    thumb = img.convert("L").resize((64, 64), Image.BILINEAR)
    tw, th = 64, 64

    def strip_var(region):
        cropped = thumb.crop(region)
        pixels = list(cropped.getdata())
        if not pixels:
            return 9999
        mean = sum(pixels) / len(pixels)
        return sum((pixel - mean) ** 2 for pixel in pixels) / len(pixels)

    sh, sw = th // 4, tw // 4
    scores = {
        "bottom": strip_var((0, th - sh, tw, th)),
        "top": strip_var((0, 0, tw, sh)),
        "left": strip_var((0, 0, sw, th)),
        "right": strip_var((tw - sw, 0, tw, th)),
    }

    if subject_bbox:
        nx1, ny1, nx2, ny2 = subject_bbox
        penalty = 1_000_000
        if ny2 > 0.60:
            scores["bottom"] += penalty
        if ny1 < 0.40:
            scores["top"] += penalty
        if nx1 < 0.35:
            scores["left"] += penalty
        if nx2 > 0.65:
            scores["right"] += penalty

    best = min(scores.values())
    chosen = "bottom" if scores["bottom"] <= best * 1.20 else min(scores, key=scores.get)
    logger.info("[LAYOUT] zone scores=%s -> %s", scores, chosen)
    return chosen


def _wrap(draw, text, x, y, font, color, max_w, shadow=False, sp=5) -> int:
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = (current + " " + word).strip()
        bb = draw.textbbox((0, 0), candidate, font=font)
        if bb[2] - bb[0] <= max_w:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)

    line_height = draw.textbbox((0, 0), "Ay", font=font)[3] + sp
    for line in lines:
        if shadow:
            draw.text((x + 3, y + 3), line, font=font, fill=(0, 0, 0, 210))
        draw.text((x, y), line, font=font, fill=color)
        y += line_height
    return y


def _center_wrap(draw, text, cx, cy, font, color, max_w, shadow=False, shadow_off=3):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = (current + " " + word).strip()
        bb = draw.textbbox((0, 0), candidate, font=font)
        if bb[2] - bb[0] <= max_w:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)

    line_height = draw.textbbox((0, 0), "Ay", font=font)[3] + 8
    y = cy - (line_height * len(lines)) // 2
    for line in lines:
        bb = draw.textbbox((0, 0), line, font=font)
        lw = bb[2] - bb[0]
        if shadow:
            draw.text((cx - lw // 2 + shadow_off, y + shadow_off), line, font=font, fill=(0, 0, 0, 200))
        draw.text((cx - lw // 2, y), line, font=font, fill=color)
        y += line_height


def _grad_line(draw, x1, y, x2, c1, c2, thickness=3):
    width = max(1, x2 - x1)
    for px in range(width):
        ratio = px / max(width - 1, 1)
        r = int(c1[0] + (c2[0] - c1[0]) * ratio)
        g = int(c1[1] + (c2[1] - c1[1]) * ratio)
        b = int(c1[2] + (c2[2] - c1[2]) * ratio)
        alpha = int(255 * (1 - ratio * 0.4))
        for offset in range(thickness):
            draw.point((x1 + px, y + offset), fill=(r, g, b, alpha))


def _badge(draw, x, y, text, font, accent, scale) -> int:
    r, g, b = accent
    pad_x, pad_y = int(14 * scale), int(6 * scale)
    bb = draw.textbbox((0, 0), text, font=font)
    width = bb[2] - bb[0] + pad_x * 2
    height = bb[3] - bb[1] + pad_y * 2
    radius = max(10, height // 2)
    draw.rounded_rectangle([x - 2, y - 2, x + width + 2, y + height + 2], radius=radius + 2, fill=(r, g, b, 35))
    draw.rounded_rectangle([x, y, x + width, y + height], radius=radius, fill=(r, g, b, 205))
    draw.text((x + pad_x, y + pad_y), text, font=font, fill="#FFFFFF")
    return y + height


def _cta_btn(draw, x, y, text, font, acc1, acc2, scale) -> int:
    r1, g1, b1 = acc1
    r2, g2, b2 = acc2
    pad_x, pad_y = int(28 * scale), int(10 * scale)
    display = f"  {text}  ->"
    bb = draw.textbbox((0, 0), display, font=font)
    width = bb[2] - bb[0] + pad_x * 2
    height = bb[3] - bb[1] + pad_y * 2
    radius = max(12, height // 2)
    draw.rounded_rectangle([x - 4, y - 4, x + width + 4, y + height + 4], radius=radius + 4, fill=(r1, g1, b1, 35))
    draw.rounded_rectangle([x, y, x + width, y + height], radius=radius, fill=((r1 + r2) // 2, (g1 + g2) // 2, (b1 + b2) // 2, 235))
    draw.text((x + pad_x, y + pad_y), display, font=font, fill="#FFFFFF")
    return y + height


def _contact(draw, x, y, max_x, font, email, phone, address, website, accent, scale):
    r, g, b = accent
    draw.line([(x, y), (max_x, y)], fill=(r, g, b, 70), width=1)
    y += int(8 * scale)
    parts = []
    if email:
        parts.append(f"Email: {email}")
    if phone:
        parts.append(f"Phone: {phone}")
    if website:
        parts.append(f"Website: {website}")
    line = " | ".join(parts)
    if line:
        y = _wrap(draw, line, x, y, font, (200, 200, 220, 200), max_x - x, sp=int(3 * scale))
    if address:
        _wrap(draw, f"Address: {address}", x, y + int(6 * scale), font, (215, 215, 230, 220), max_x - x, sp=int(3 * scale))


def _plain_chip(draw, x, y, w, h, text, font, accent):
    r, g, b = accent
    draw.rounded_rectangle([x, y, x + w, y + h], radius=max(8, h // 2), fill=(18, 24, 36, 190), outline=(r, g, b, 120), width=2)
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((x + (w - tw) // 2, y + (h - th) // 2 - 1), text, font=font, fill="#F4F7FB")


def _h_layout(base, W, H, zone, headline, desc, cta, email, phone, address, website, acc1, acc2):
    has_contact = bool(email or phone or address or website)
    panel_h = int(H * (0.40 if has_contact else 0.34))
    panel_top = (H - panel_h) if zone == "bottom" else 0
    reverse = zone == "top"

    panel = Image.new("RGBA", (W, panel_h), (0, 0, 0, 0))
    panel_draw = ImageDraw.Draw(panel)
    dr = max(0, int(6 + acc1[0] * 0.04))
    dg = max(0, int(4 + acc1[1] * 0.04))
    db = max(0, int(14 + acc1[2] * 0.07))
    for y in range(panel_h):
        ratio = (1.0 - y / panel_h) if reverse else (y / panel_h)
        alpha = int(20 + 220 * (ratio ** 0.65))
        panel_draw.line([(0, y), (W, y)], fill=(dr, dg, db, alpha))

    edge_y = (panel_h - 1) if not reverse else 0
    for x in range(W):
        ratio = x / max(W - 1, 1)
        r = int(acc1[0] + (acc2[0] - acc1[0]) * ratio)
        g = int(acc1[1] + (acc2[1] - acc1[1]) * ratio)
        b = int(acc1[2] + (acc2[2] - acc1[2]) * ratio)
        panel.putpixel((x, edge_y), (r, g, b, 210))

    base.paste(panel, (0, panel_top), panel)
    draw = ImageDraw.Draw(base)
    scale = W / 1080
    margin = int(46 * scale)
    y = panel_top + int(22 * scale) if zone == "bottom" else int(18 * scale)

    y = _badge(draw, margin, y, _pick_badge(), _font(int(20 * scale), True), acc1, scale)
    y += int(12 * scale)
    _grad_line(draw, margin, y, margin + int(W * 0.55), acc1, acc2, max(3, int(3 * scale)))
    y += int(10 * scale)
    y = _wrap(draw, headline.upper(), margin, y, _font(int(58 * scale), True), "#FFFFFF", W - margin * 2, shadow=True, sp=int(4 * scale))
    y += int(6 * scale)
    y = _wrap(draw, desc, margin, y, _font(int(26 * scale)), "#CCCCEE", W - margin * 2, sp=int(4 * scale))
    y += int(16 * scale)
    y = _cta_btn(draw, margin, y, cta, _font(int(28 * scale), True), acc1, acc2, scale)
    y += int(12 * scale)
    if email or phone or address or website:
        _contact(draw, margin, y, W - margin, _font(int(20 * scale)), email, phone, address, website, acc1, scale)
    return base


def _v_layout(base, W, H, zone, headline, desc, cta, email, phone, address, website, acc1, acc2):
    panel_w = int(W * 0.40)
    panel_x = 0 if zone == "left" else W - panel_w
    reverse = zone == "left"

    panel = Image.new("RGBA", (panel_w, H), (0, 0, 0, 0))
    panel_draw = ImageDraw.Draw(panel)
    dr = max(0, int(6 + acc1[0] * 0.04))
    dg = max(0, int(4 + acc1[1] * 0.04))
    db = max(0, int(14 + acc1[2] * 0.07))
    for x in range(panel_w):
        ratio = (1.0 - x / panel_w) if reverse else (x / panel_w)
        alpha = int(20 + 220 * (ratio ** 0.65))
        panel_draw.line([(x, 0), (x, H)], fill=(dr, dg, db, alpha))

    edge_x = (panel_w - 1) if not reverse else 0
    for y in range(H):
        ratio = y / max(H - 1, 1)
        r = int(acc1[0] + (acc2[0] - acc1[0]) * ratio)
        g = int(acc1[1] + (acc2[1] - acc1[1]) * ratio)
        b = int(acc1[2] + (acc2[2] - acc1[2]) * ratio)
        panel.putpixel((edge_x, y), (r, g, b, 200))

    base.paste(panel, (panel_x, 0), panel)
    draw = ImageDraw.Draw(base)
    scale = W / 1080
    sc = scale * 0.9
    margin = int(36 * scale)
    tx = panel_x + margin
    max_w = panel_w - margin * 2
    y = int(H * 0.18)

    y = _badge(draw, tx, y, _pick_badge(), _font(int(18 * sc), True), acc1, sc)
    y += int(10 * scale)
    _grad_line(draw, tx, y, tx + max_w, acc1, acc2, max(2, int(2 * sc)))
    y += int(8 * scale)
    y = _wrap(draw, headline.upper(), tx, y, _font(int(48 * sc), True), "#FFFFFF", max_w, shadow=True, sp=int(3 * scale))
    y += int(6 * scale)
    y = _wrap(draw, desc, tx, y, _font(int(22 * sc)), "#CCCCEE", max_w, sp=int(4 * scale))
    y += int(14 * scale)
    y = _cta_btn(draw, tx, y, cta, _font(int(24 * sc), True), acc1, acc2, sc)
    y += int(10 * scale)
    if email or phone or address or website:
        _contact(draw, tx, y, tx + max_w, _font(int(18 * sc)), email, phone, address, website, acc1, sc)
    return base


def _marketplace_layout(base, W, H, headline, desc, cta, platform, phone, address, website, acc1, acc2):
    scale = max(W / 1080, H / 1080)
    margin = int(34 * scale)
    panel_h = int(H * 0.34)
    panel_top = H - panel_h

    overlay = Image.new("RGBA", (W, panel_h), (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    for y in range(panel_h):
        ratio = y / max(panel_h - 1, 1)
        alpha = int(72 + 170 * (ratio ** 0.7))
        overlay_draw.line([(0, y), (W, y)], fill=(12, 15, 23, alpha))
    base.paste(overlay, (0, panel_top), overlay)

    draw = ImageDraw.Draw(base)
    chip_font = _font(int(18 * scale), True)
    small_font = _font(int(20 * scale))
    price_font = _font(int(44 * scale), True)
    headline_font = _font(int(42 * scale), True)
    body_font = _font(int(24 * scale))

    top_y = panel_top + int(24 * scale)
    top_y = _badge(draw, margin, top_y, f"{platform.title()} ready", chip_font, acc1, scale)
    chip_width = int(230 * scale)
    chip_x = max(margin, W - margin - chip_width)
    _plain_chip(draw, chip_x, panel_top + int(24 * scale), chip_width, int(42 * scale), "Photo-led ad layout", small_font, acc2)

    price_y = top_y + int(10 * scale)
    draw.text((margin, price_y), cta.upper(), font=price_font, fill="#FFFFFF")

    headline_y = price_y + int(54 * scale)
    headline_bottom = _wrap(draw, headline, margin, headline_y, headline_font, "#FFFFFF", W - margin * 2, shadow=True, sp=int(4 * scale))
    desc_bottom = _wrap(draw, desc, margin, headline_bottom + int(8 * scale), body_font, "#D7DCEC", W - margin * 2, sp=int(5 * scale))

    meta_items = [item for item in [phone, address, website] if item]
    if meta_items:
        _wrap(draw, " | ".join(meta_items[:3]), margin, desc_bottom + int(10 * scale), small_font, "#B9C0D4", W - margin * 2, sp=int(3 * scale))

    footer_y = H - int(54 * scale)
    draw.line([(margin, footer_y - int(14 * scale)), (W - margin, footer_y - int(14 * scale))], fill=(*acc1, 80), width=max(1, int(2 * scale)))
    draw.text((margin, footer_y), "AdZap listing creative", font=small_font, fill=(225, 229, 240, 210))
    footer_text = website or "Upload photo + get ad copy"
    footer_bb = draw.textbbox((0, 0), footer_text, font=small_font)
    draw.text((W - margin - (footer_bb[2] - footer_bb[0]), footer_y), footer_text, font=small_font, fill=(*acc2, 190))
    return base


def compose_ad_poster(
    image_bytes: bytes,
    headline: str,
    description: str,
    cta: str,
    platform="instagram",
    mode="text",
    company_email=None,
    company_phone=None,
    company_address=None,
    company_website=None,
    subject_bbox=None,
) -> bytes:
    try:
        base = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
        width, height = base.size
        _, _, acc1_hex, acc2_hex = random.choice(PALETTES)
        acc1 = _hex(acc1_hex)
        acc2 = _hex(acc2_hex)

        if mode == "image":
            base = _marketplace_layout(
                base,
                width,
                height,
                headline,
                description,
                cta,
                platform,
                company_phone,
                company_address,
                company_website,
                acc1,
                acc2,
            )
        else:
            zone = _find_best_text_zone(base.convert("RGB"), subject_bbox)
            if zone in ("bottom", "top"):
                base = _h_layout(base, width, height, zone, headline, description, cta, company_email, company_phone, company_address, company_website, acc1, acc2)
            else:
                base = _v_layout(base, width, height, zone, headline, description, cta, company_email, company_phone, company_address, company_website, acc1, acc2)

        output = Image.alpha_composite(Image.new("RGBA", base.size, (0, 0, 0, 255)), base)
        buffer = io.BytesIO()
        output.convert("RGB").save(buffer, format="PNG")
        return buffer.getvalue()
    except Exception as exc:
        logger.error("compose_ad_poster error: %s", exc)
        return image_bytes


def create_ad_card(
    headline: str,
    description: str,
    cta: str,
    palette_index: int = -1,
    company_email=None,
    company_phone=None,
    company_address=None,
    company_website=None,
) -> bytes:
    width, height = 1080, 1080
    img = Image.new("RGB", (width, height), "#07080F")
    palette = PALETTES[palette_index % len(PALETTES)] if palette_index >= 0 else random.choice(PALETTES)
    bg_dark, bg_mid, a1h, a2h = palette
    acc1, acc2 = _hex(a1h), _hex(a2h)
    dark, mid = _hex(bg_dark), _hex(bg_mid)

    draw = ImageDraw.Draw(img)
    for y in range(height):
        ratio = y / height
        r = int(dark[0] + (mid[0] - dark[0]) * ratio)
        g = int(dark[1] + (mid[1] - dark[1]) * ratio)
        b = int(dark[2] + (mid[2] - dark[2]) * ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    img = img.convert("RGBA")
    for cx, cy, rad, max_alpha in [
        (width * 0.8, height * 0.15, 300, 35),
        (width * 0.1, height * 0.85, 250, 28),
        (width * 0.5, height * 0.5, 400, 18),
    ]:
        overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        for step in range(5, 0, -1):
            radius = int(rad * step / 5)
            alpha = int(max_alpha * (1 - step / 5) + 3)
            overlay_draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=(*acc1, alpha))
        img = Image.alpha_composite(img, overlay)

    draw = ImageDraw.Draw(img)
    draw.line([(0, height * 0.35), (width * 0.4, 0)], fill=(*acc1, 50), width=2)
    draw.line([(width, height * 0.65), (width * 0.6, height)], fill=(*acc2, 50), width=2)
    for x in range(width):
        ratio = x / max(width - 1, 1)
        r = int(acc1[0] + (acc2[0] - acc1[0]) * ratio)
        g = int(acc1[1] + (acc2[1] - acc1[1]) * ratio)
        b = int(acc1[2] + (acc2[2] - acc1[2]) * ratio)
        draw.line([(x, 0), (x, 5)], fill=(r, g, b, 255))

    scale = width / 1080
    margin = int(60 * scale)
    badge_font = _font(int(22 * scale), True)
    headline_font = _font(int(78 * scale), True)
    desc_font = _font(int(34 * scale))
    cta_font = _font(int(36 * scale), True)
    small_font = _font(int(20 * scale))

    badge = _pick_badge()
    bb = draw.textbbox((0, 0), badge, font=badge_font)
    badge_w = bb[2] - bb[0]
    pad_x, pad_y = int(20 * scale), int(8 * scale)
    badge_x = width // 2 - (badge_w + pad_x * 2) // 2
    badge_y = int(height * 0.12)
    badge_h = bb[3] - bb[1] + pad_y * 2
    r, g, b = acc1
    draw.rounded_rectangle([badge_x - pad_x, badge_y - pad_y, badge_x + badge_w + pad_x, badge_y + badge_h - pad_y], radius=badge_h // 2, fill=(r, g, b, 200))
    draw.text((badge_x, badge_y), badge, font=badge_font, fill="#FFFFFF")

    _center_wrap(draw, headline.upper(), width // 2, int(height * 0.32), headline_font, "#FFFFFF", width - margin * 2, shadow=True)

    line_width = int(width * 0.35)
    line_y = int(height * 0.54)
    for x in range(line_width):
        ratio = x / max(line_width - 1, 1)
        r2 = int(acc1[0] + (acc2[0] - acc1[0]) * ratio)
        g2 = int(acc1[1] + (acc2[1] - acc1[1]) * ratio)
        b2 = int(acc1[2] + (acc2[2] - acc1[2]) * ratio)
        draw.line([(width // 2 - line_width // 2 + x, line_y), (width // 2 - line_width // 2 + x, line_y + 3)], fill=(r2, g2, b2, 220))

    _center_wrap(draw, description, width // 2, int(height * 0.60), desc_font, "#CCCCEE", width - margin * 2)

    bb2 = draw.textbbox((0, 0), cta, font=cta_font)
    button_w = bb2[2] - bb2[0] + int(70 * scale)
    button_h = bb2[3] - bb2[1] + int(28 * scale)
    button_x = width // 2 - button_w // 2
    button_y = int(height * 0.76)
    draw.rounded_rectangle([button_x - 4, button_y - 4, button_x + button_w + 4, button_y + button_h + 4], radius=button_h // 2 + 4, fill=(r, g, b, 40))
    draw.rounded_rectangle([button_x, button_y, button_x + button_w, button_y + button_h], radius=button_h // 2, fill=(r, g, b, 220))
    cta_display = f"  {cta}  ->"
    bb3 = draw.textbbox((0, 0), cta_display, font=cta_font)
    tw, th = bb3[2] - bb3[0], bb3[3] - bb3[1]
    draw.text((width // 2 - tw // 2, button_y + (button_h - th) // 2), cta_display, font=cta_font, fill="#FFFFFF")

    contact_y = button_y + button_h + int(22 * scale)
    info_parts = []
    if company_email:
        info_parts.append(company_email)
    if company_phone:
        info_parts.append(company_phone)
    if company_website:
        info_parts.append(company_website)
    if info_parts:
        _center_wrap(draw, " | ".join(info_parts), width // 2, contact_y, small_font, "#CCCCEE", width - margin * 2)
    if company_address:
        _center_wrap(draw, company_address, width // 2, contact_y + int(34 * scale), small_font, "#CCCCEE", width - margin * 2)

    footer = company_website or "AdZap creative"
    footer_bb = draw.textbbox((0, 0), footer, font=small_font)
    draw.text((width // 2 - (footer_bb[2] - footer_bb[0]) // 2, height - int(44 * scale)), footer, font=small_font, fill=(*acc2, 150))

    buffer = io.BytesIO()
    img.convert("RGB").save(buffer, format="PNG")
    return buffer.getvalue()
