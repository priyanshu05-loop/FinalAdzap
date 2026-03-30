from PIL import Image, ImageDraw, ImageFont
import io
import random
import logging

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# Color palettes  (bg_dark, bg_mid, accent1, accent2)
# ─────────────────────────────────────────────────────────────────────────────
PALETTES = [
    ("#0D0D1A", "#1A1A3E", "#7C3AED", "#A855F7"),   # Galaxy purple
    ("#0A1628", "#0F2D5A", "#0EA5E9", "#38BDF8"),   # Deep ocean blue
    ("#0F1A12", "#1A3A22", "#22C55E", "#86EFAC"),   # Forest green
    ("#1A0A0A", "#3A1010", "#EF4444", "#F87171"),   # Crimson red
    ("#0A0A1A", "#1A1A2E", "#F59E0B", "#FCD34D"),   # Gold luxury
    ("#0D1117", "#1C2333", "#EC4899", "#F9A8D4"),   # Neon pink
]


# ─────────────────────────────────────────────────────────────────────────────
# Dynamic zone finder  — picks the region with least "content" (most BG)
# ─────────────────────────────────────────────────────────────────────────────
def _find_best_text_zone(img: Image.Image, subject_bbox) -> str:
    """
    Return one of: 'bottom', 'top', 'left', 'right'.

    Priority:
    1. If YOLO bbox is provided, apply huge penalty to zones the subject occupies.
    2. Measure pixel variance of each candidate strip — lower = more flat BG.
    3. Prefer 'bottom' (natural ad reading order) when within 20 % of best.
    """
    thumb = img.convert("L").resize((64, 64), Image.BILINEAR)
    tw, th = 64, 64

    def strip_var(region):
        cropped = thumb.crop(region)
        px = list(cropped.getdata())
        if not px:
            return 9999
        mean = sum(px) / len(px)
        return sum((p - mean) ** 2 for p in px) / len(px)

    sh, sw = th // 4, tw // 4
    scores = {
        "bottom": strip_var((0, th - sh, tw, th)),
        "top":    strip_var((0, 0,        tw, sh)),
        "left":   strip_var((0, 0,        sw, th)),
        "right":  strip_var((tw - sw, 0,  tw, th)),
    }

    if subject_bbox:
        nx1, ny1, nx2, ny2 = subject_bbox
        PENALTY = 1_000_000
        if ny2 > 0.60:
            scores["bottom"] += PENALTY
        if ny1 < 0.40:
            scores["top"]    += PENALTY
        if nx1 < 0.35:
            scores["left"]   += PENALTY
        if nx2 > 0.65:
            scores["right"]  += PENALTY

    best = min(scores.values())
    # Strongly prefer bottom — more natural for ads
    chosen = "bottom" if scores["bottom"] <= best * 1.20 else min(scores, key=scores.get)
    logger.info(f"[LAYOUT] zone scores={scores} → {chosen}")
    return chosen


# ─────────────────────────────────────────────────────────────────────────────
# Public compositor
# ─────────────────────────────────────────────────────────────────────────────
def compose_ad_poster(
    image_bytes: bytes,
    headline: str,
    description: str,
    cta: str,
    company_email=None,
    company_phone=None,
    company_address=None,
    company_website=None,
    subject_bbox=None,
) -> bytes:
    """
    Dynamic, zone-aware ad poster:
    - Runs fast image analysis to pick the region with fewest product pixels
      (top / bottom / left / right).
    - If YOLO subject_bbox is provided, avoids that zone entirely.
    - Renders a premium gradient panel with badge, headline, description,
      CTA pill button, and contact info — all OUTSIDE the product area.
    """
    try:
        base = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
        W, H = base.size

        _, _, acc1_hex, acc2_hex = random.choice(PALETTES)
        acc1 = _hex(acc1_hex)
        acc2 = _hex(acc2_hex)

        zone = _find_best_text_zone(base.convert("RGB"), subject_bbox)

        if zone in ("bottom", "top"):
            base = _h_layout(base, W, H, zone, headline, description, cta,
                             company_email, company_phone, company_address,
                             company_website, acc1, acc2)
        else:
            base = _v_layout(base, W, H, zone, headline, description, cta,
                             company_email, company_phone, company_address,
                             company_website, acc1, acc2)

        out = Image.alpha_composite(Image.new("RGBA", base.size, (0, 0, 0, 255)), base)
        buf = io.BytesIO()
        out.convert("RGB").save(buf, format="PNG")
        return buf.getvalue()

    except Exception as e:
        logger.error(f"compose_ad_poster error: {e}")
        return image_bytes


# ─────────────────────────────────────────────────────────────────────────────
# Horizontal layout  (top or bottom strip)
# ─────────────────────────────────────────────────────────────────────────────
def _h_layout(base, W, H, zone, headline, desc, cta, email, phone, address, website, acc1, acc2):
    has_contact = bool(email or phone or address or website)
    panel_h = int(H * (0.40 if has_contact else 0.34))
    panel_top = (H - panel_h) if zone == "bottom" else 0
    reverse = (zone == "top")       # gradient direction

    # Gradient panel
    panel = Image.new("RGBA", (W, panel_h), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    dr = max(0, int(6  + acc1[0] * 0.04))
    dg = max(0, int(4  + acc1[1] * 0.04))
    db = max(0, int(14 + acc1[2] * 0.07))
    for y in range(panel_h):
        ratio = (1.0 - y / panel_h) if reverse else (y / panel_h)
        alpha = int(20 + 220 * (ratio ** 0.65))
        pd.line([(0, y), (W, y)], fill=(dr, dg, db, alpha))

    # Glow edge
    edge_y = (panel_h - 1) if not reverse else 0
    for x in range(W):
        t = x / max(W - 1, 1)
        r = int(acc1[0] + (acc2[0] - acc1[0]) * t)
        g = int(acc1[1] + (acc2[1] - acc1[1]) * t)
        b = int(acc1[2] + (acc2[2] - acc1[2]) * t)
        panel.putpixel((x, edge_y), (r, g, b, 210))
        ey2 = max(0, edge_y + (1 if reverse else -1))
        if 0 <= ey2 < panel_h:
            panel.putpixel((x, ey2), (r, g, b, 80))

    base.paste(panel, (0, panel_top), panel)
    draw = ImageDraw.Draw(base)
    scale = W / 1080
    margin = int(46 * scale)
    y = panel_top + int(22 * scale) if zone == "bottom" else int(18 * scale)

    # Corner decorators always in image corners (visible regardless of zone)
    _logo_box(draw, margin, int(18 * scale), scale, acc1,
              _font(int(17 * scale), bold=True))
    _social_icons(draw, W, int(18 * scale), scale,
                  _font(int(20 * scale)), acc1)

    # Badge
    y = _badge(draw, margin, y, _pick_badge(), _font(int(20 * scale), True),
               acc1, scale)
    y += int(12 * scale)

    # Accent line
    _grad_line(draw, margin, y, margin + int(W * .55), acc1, acc2,
               max(3, int(3 * scale)))
    y += int(10 * scale)

    # Headline
    y = _wrap(draw, headline.upper(), margin, y, _font(int(58 * scale), True),
              "#FFFFFF", W - margin * 2, shadow=True, sp=int(4 * scale))
    y += int(6 * scale)

    # Description
    y = _wrap(draw, desc, margin, y, _font(int(26 * scale)),
              "#CCCCEE", W - margin * 2, sp=int(4 * scale))
    y += int(16 * scale)

    # CTA
    y = _cta_btn(draw, margin, y, cta, _font(int(28 * scale), True),
                 acc1, acc2, scale)
    y += int(12 * scale)

    # Contact
    if email or phone or address or website:
        _contact(draw, margin, y, W - margin, _font(int(20 * scale)), email, phone,
                 address, website, acc1, scale)

    _site_tag(draw, W, H, scale, _font(int(20 * scale)), acc2, website)
    return base


# ─────────────────────────────────────────────────────────────────────────────
# Vertical layout  (left or right side strip)
# ─────────────────────────────────────────────────────────────────────────────
def _v_layout(base, W, H, zone, headline, desc, cta, email, phone, address, website, acc1, acc2):
    panel_w = int(W * 0.40)
    panel_x = 0 if zone == "left" else W - panel_w
    reverse = (zone == "left")

    panel = Image.new("RGBA", (panel_w, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    dr = max(0, int(6  + acc1[0] * 0.04))
    dg = max(0, int(4  + acc1[1] * 0.04))
    db = max(0, int(14 + acc1[2] * 0.07))
    for x in range(panel_w):
        ratio = (1.0 - x / panel_w) if reverse else (x / panel_w)
        alpha = int(20 + 220 * (ratio ** 0.65))
        pd.line([(x, 0), (x, H)], fill=(dr, dg, db, alpha))

    edge_x = (panel_w - 1) if not reverse else 0
    for y in range(H):
        t = y / max(H - 1, 1)
        r = int(acc1[0] + (acc2[0] - acc1[0]) * t)
        g = int(acc1[1] + (acc2[1] - acc1[1]) * t)
        b = int(acc1[2] + (acc2[2] - acc1[2]) * t)
        panel.putpixel((edge_x, y), (r, g, b, 200))

    base.paste(panel, (panel_x, 0), panel)
    draw = ImageDraw.Draw(base)
    scale = W / 1080
    sc = scale * 0.9
    margin = int(36 * scale)
    tx = panel_x + margin
    max_w = panel_w - margin * 2
    y = int(H * 0.18)

    _logo_box(draw, tx, int(18 * scale), sc, acc1, _font(int(15 * sc), True))

    y = _badge(draw, tx, y, _pick_badge(), _font(int(18 * sc), True), acc1, sc)
    y += int(10 * scale)

    _grad_line(draw, tx, y, tx + max_w, acc1, acc2, max(2, int(2 * sc)))
    y += int(8 * scale)

    y = _wrap(draw, headline.upper(), tx, y, _font(int(48 * sc), True),
              "#FFFFFF", max_w, shadow=True, sp=int(3 * scale))
    y += int(6 * scale)

    y = _wrap(draw, desc, tx, y, _font(int(22 * sc)),
              "#CCCCEE", max_w, sp=int(4 * scale))
    y += int(14 * scale)

    y = _cta_btn(draw, tx, y, cta, _font(int(24 * sc), True), acc1, acc2, sc)
    y += int(10 * scale)

    if email or phone or address or website:
        _contact(draw, tx, y, tx + max_w, _font(int(18 * sc)), email, phone,
                 address, website, acc1, sc)

    _site_tag(draw, W, H, scale, _font(int(20 * scale)), acc2, website)
    return base


# ─────────────────────────────────────────────────────────────────────────────
# Drawing helpers
# ─────────────────────────────────────────────────────────────────────────────

def _font(size: int, bold: bool = False):
    names = (
        ["arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf", "DejaVuSans.ttf"]
        if bold else
        ["arial.ttf", "DejaVuSans.ttf", "arialbd.ttf"]
    )
    for n in names:
        try:
            return ImageFont.truetype(n, max(1, size))
        except Exception:
            pass
    return ImageFont.load_default()


def _pick_badge():
    return random.choice([
        "✦ NEW ARRIVAL", "🔥 HOT DEAL", "⚡ LIMITED OFFER",
        "★ EXCLUSIVE", "✦ PREMIUM PICK", "🎯 BEST SELLER",
    ])


def _logo_box(draw, x, y, scale, accent, font):
    bw, bh = int(88 * scale), int(30 * scale)
    r, g, b = accent
    draw.rounded_rectangle([x, y, x + bw, y + bh], radius=int(6 * scale),
                            outline=(r, g, b, 200), width=max(1, int(1.5 * scale)),
                            fill=(r, g, b, 25))
    txt = "LOGO HERE"
    bb = draw.textbbox((0, 0), txt, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((x + (bw - tw) // 2, y + (bh - th) // 2), txt,
              font=font, fill=(r, g, b, 190))


def _social_icons(draw, W, y, scale, font, accent):
    r, g, b = accent
    margin = int(46 * scale)
    size = int(22 * scale)
    x = W - margin
    for icon in reversed(["f", "in", "✈"]):
        draw.ellipse([x - size, y, x, y + size],
                     outline=(r, g, b, 160), width=max(1, int(1.5 * scale)))
        bb = draw.textbbox((0, 0), icon, font=font)
        iw, ih = bb[2] - bb[0], bb[3] - bb[1]
        draw.text((x - size + (size - iw) // 2, y + (size - ih) // 2),
                  icon, font=font, fill=(r, g, b, 200))
        x -= size + int(10 * scale)


def _badge(draw, x, y, text, font, accent, scale) -> int:
    r, g, b = accent
    px, py = int(14 * scale), int(6 * scale)
    bb = draw.textbbox((0, 0), text, font=font)
    bw = bb[2] - bb[0] + px * 2
    bh = bb[3] - bb[1] + py * 2
    rad = bh // 2
    draw.rounded_rectangle([x - 2, y - 2, x + bw + 2, y + bh + 2],
                            radius=rad + 2, fill=(r, g, b, 35))
    draw.rounded_rectangle([x, y, x + bw, y + bh], radius=rad,
                            fill=(r, g, b, 200))
    draw.text((x + px, y + py), text, font=font, fill="#FFFFFF")
    return y + bh


def _grad_line(draw, x1, y, x2, c1, c2, thickness=3):
    w = x2 - x1
    for px in range(w):
        t = px / max(w - 1, 1)
        r = int(c1[0] + (c2[0] - c1[0]) * t)
        g = int(c1[1] + (c2[1] - c1[1]) * t)
        b = int(c1[2] + (c2[2] - c1[2]) * t)
        alpha = int(255 * (1 - t * 0.4))
        for k in range(thickness):
            draw.point((x1 + px, y + k), fill=(r, g, b, alpha))


def _wrap(draw, text, x, y, font, color, max_w,
          shadow=False, sp=5) -> int:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        bb = draw.textbbox((0, 0), test, font=font)
        if bb[2] - bb[0] <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    lh = draw.textbbox((0, 0), "Ay", font=font)[3] + sp
    for line in lines:
        if shadow:
            draw.text((x + 3, y + 3), line, font=font, fill=(0, 0, 0, 210))
        draw.text((x, y), line, font=font, fill=color)
        y += lh
    return y


def _cta_btn(draw, x, y, text, font, acc1, acc2, scale) -> int:
    r1, g1, b1 = acc1
    r2, g2, b2 = acc2
    px, py = int(32 * scale), int(12 * scale)
    display = f"  {text}  \u2192"
    bb = draw.textbbox((0, 0), display, font=font)
    bw = bb[2] - bb[0] + px * 2
    bh = bb[3] - bb[1] + py * 2
    rad = bh // 2
    draw.rounded_rectangle([x - 4, y - 4, x + bw + 4, y + bh + 4],
                            radius=rad + 4, fill=(r1, g1, b1, 40))
    mr = (r1 + r2) // 2
    mg = (g1 + g2) // 2
    mb = (b1 + b2) // 2
    draw.rounded_rectangle([x, y, x + bw, y + bh], radius=rad,
                            fill=(mr, mg, mb, 230))
    hi_h = max(2, bh // 5)
    draw.rounded_rectangle([x + 2, y + 2, x + bw - 2, y + hi_h],
                            radius=rad, fill=(255, 255, 255, 35))
    draw.text((x + px, y + py), display, font=font, fill="#FFFFFF")
    return y + bh


def _contact(draw, x, y, max_x, font, email, phone, address, website, accent, scale):
    r, g, b = accent
    draw.line([(x, y), (max_x, y)], fill=(r, g, b, 70), width=1)
    y += int(8 * scale)
    parts = []
    if email:
        parts.append(f"\u2709  {email}")
    if phone:
        parts.append(f"\u2706  {phone}")
    if website:
        parts.append(f"\U0001F310  {website}")

    line = "   |   ".join(parts)
    if line:
        y = _wrap(draw, line, x, y, font, (200, 200, 220, 200), max_x - x, sp=int(3 * scale))

    if address:
        _wrap(draw, f"\U0001F4CD  {address}", x, y + int(6 * scale), font,
              (215, 215, 230, 220), max_x - x, sp=int(3 * scale))


def _site_tag(draw, W, H, scale, font, accent, website=None):
    r, g, b = accent
    margin = int(46 * scale)
    txt = website or "www.yourwebsite.com"
    bb = draw.textbbox((0, 0), txt, font=font)
    draw.text((W - margin - (bb[2] - bb[0]), H - int(36 * scale)),
              txt, font=font, fill=(r, g, b, 160))


# ─────────────────────────────────────────────────────────────────────────────
# Fallback Pillow ad card
# ─────────────────────────────────────────────────────────────────────────────
def create_ad_card(headline: str, description: str, cta: str,
                   palette_index: int = -1, company_email=None,
                   company_phone=None, company_address=None,
                   company_website=None) -> bytes:
    """Premium Pillow-rendered fallback card when all AI image gen fails."""
    W, H = 1080, 1080
    img = Image.new("RGB", (W, H), "#07080F")
    pal = PALETTES[palette_index % len(PALETTES)] if palette_index >= 0 else random.choice(PALETTES)
    bg_dark, bg_mid, a1h, a2h = pal
    acc1, acc2 = _hex(a1h), _hex(a2h)
    dark, mid = _hex(bg_dark), _hex(bg_mid)

    draw = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        r = int(dark[0] + (mid[0] - dark[0]) * t)
        g = int(dark[1] + (mid[1] - dark[1]) * t)
        b = int(dark[2] + (mid[2] - dark[2]) * t)
        draw.line([(0, y), (W, y)], fill=(r, g, b))

    img = img.convert("RGBA")
    for cx, cy, rad, amax in [
        (W * .8, H * .15, 300, 35),
        (W * .1, H * .85, 250, 28),
        (W * .5, H * .5, 400, 18),
    ]:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        for step in range(5, 0, -1):
            rs = int(rad * step / 5)
            a = int(amax * (1 - step / 5) + 3)
            od.ellipse([cx - rs, cy - rs, cx + rs, cy + rs], fill=(*acc1, a))
        img = Image.alpha_composite(img, ov)

    draw = ImageDraw.Draw(img)
    draw.line([(0, H * .35), (W * .4, 0)], fill=(*acc1, 50), width=2)
    draw.line([(W, H * .65), (W * .6, H)], fill=(*acc2, 50), width=2)
    for x in range(W):
        t = x / max(W - 1, 1)
        r = int(acc1[0] + (acc2[0] - acc1[0]) * t)
        g = int(acc1[1] + (acc2[1] - acc1[1]) * t)
        b = int(acc1[2] + (acc2[2] - acc1[2]) * t)
        draw.line([(x, 0), (x, 5)], fill=(r, g, b, 255))

    scale = W / 1080
    margin = int(60 * scale)
    f_b  = _font(int(22 * scale), True)
    f_hl = _font(int(78 * scale), True)
    f_d  = _font(int(34 * scale))
    f_c  = _font(int(36 * scale), True)
    f_sm = _font(int(20 * scale))

    badge = _pick_badge()
    bb = draw.textbbox((0, 0), badge, font=f_b)
    bw = bb[2] - bb[0]
    bpx, bpy = int(20 * scale), int(8 * scale)
    bx = W // 2 - (bw + bpx * 2) // 2
    by = int(H * .12)
    by_h = bb[3] - bb[1] + bpy * 2
    r, g, b = acc1
    draw.rounded_rectangle([bx - bpx, by - bpy, bx + bw + bpx, by + by_h - bpy],
                            radius=by_h // 2, fill=(r, g, b, 200))
    draw.text((bx, by), badge, font=f_b, fill="#FFFFFF")

    _center_wrap(draw, headline.upper(), W // 2, int(H * .32),
                 f_hl, "#FFFFFF", W - margin * 2, shadow=True)

    dw = int(W * .35)
    dy = int(H * .54)
    for x in range(dw):
        t = x / max(dw - 1, 1)
        r2 = int(acc1[0] + (acc2[0] - acc1[0]) * t)
        g2 = int(acc1[1] + (acc2[1] - acc1[1]) * t)
        b2 = int(acc1[2] + (acc2[2] - acc1[2]) * t)
        draw.line([(W // 2 - dw // 2 + x, dy), (W // 2 - dw // 2 + x, dy + 3)],
                  fill=(r2, g2, b2, 220))

    _center_wrap(draw, description, W // 2, int(H * .60),
                 f_d, "#CCCCEE", W - margin * 2)

    bb2 = draw.textbbox((0, 0), cta, font=f_c)
    bw2 = bb2[2] - bb2[0] + int(70 * scale)
    bh2 = bb2[3] - bb2[1] + int(28 * scale)
    bx2 = W // 2 - bw2 // 2
    by2 = int(H * .76)
    r, g, b = acc1
    draw.rounded_rectangle([bx2 - 4, by2 - 4, bx2 + bw2 + 4, by2 + bh2 + 4],
                            radius=bh2 // 2 + 4, fill=(r, g, b, 40))
    draw.rounded_rectangle([bx2, by2, bx2 + bw2, by2 + bh2],
                            radius=bh2 // 2, fill=(r, g, b, 220))
    cta_d = f"  {cta}  \u2192"
    bb3 = draw.textbbox((0, 0), cta_d, font=f_c)
    tw, th = bb3[2] - bb3[0], bb3[3] - bb3[1]
    draw.text((W // 2 - tw // 2, by2 + (bh2 - th) // 2), cta_d, font=f_c, fill="#FFFFFF")

    stars = "\u2605 \u2605 \u2605 \u2605 \u2605"
    sb = draw.textbbox((0, 0), stars, font=f_sm)
    draw.text((W // 2 - (sb[2] - sb[0]) // 2, by2 + bh2 + int(18 * scale)),
              stars, font=f_sm, fill=(*acc2, 200))

    contact_y = by2 + bh2 + int(18 * scale)
    info_parts = []
    if company_email:
        info_parts.append(company_email)
    if company_phone:
        info_parts.append(company_phone)
    if company_website:
        info_parts.append(company_website)
    if info_parts:
        _center_wrap(draw, " | ".join(info_parts), W // 2, contact_y,
                     f_sm, "#CCCCEE", W - margin * 2)

    if company_address:
        _center_wrap(draw, company_address, W // 2, contact_y + int(34 * scale),
                     f_sm, "#CCCCEE", W - margin * 2)

    site = company_website or "www.yourwebsite.com"
    sc2 = draw.textbbox((0, 0), site, font=f_sm)
    draw.text((W // 2 - (sc2[2] - sc2[0]) // 2, H - int(44 * scale)),
              site, font=f_sm, fill=(*acc2, 150))
    wm = "\u26a1 AdZap"
    draw.text((margin, H - int(44 * scale)), wm, font=f_sm, fill=(*acc1, 180))

    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="PNG")
    return buf.getvalue()


def _center_wrap(draw, text, cx, cy, font, color, max_w,
                 shadow=False, shadow_off=3):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        bb = draw.textbbox((0, 0), test, font=font)
        if bb[2] - bb[0] <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    lh = draw.textbbox((0, 0), "Ay", font=font)[3] + 8
    y = cy - (lh * len(lines)) // 2
    for line in lines:
        bb = draw.textbbox((0, 0), line, font=font)
        lw = bb[2] - bb[0]
        if shadow:
            draw.text((cx - lw // 2 + shadow_off, y + shadow_off),
                      line, font=font, fill=(0, 0, 0, 200))
        draw.text((cx - lw // 2, y), line, font=font, fill=color)
        y += lh


def _hex(h: str) -> tuple:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
